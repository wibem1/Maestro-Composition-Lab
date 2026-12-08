"""Reproduce the file-based tests with the original Linux CLI (Python 3.10+)."""
import argparse
import hashlib
import json
from pathlib import Path
import select
import subprocess
import tempfile
import xml.etree.ElementTree as ET


class Engine:
    def __init__(self, binary, root, limit=120):
        self.binary, self.root, self.limit = binary, root, limit
        self.stderr = (root / "mcp.stderr").open("w")
        self.process = subprocess.Popen(
            [binary, "mcp", "--root", root], stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=self.stderr,
        )
        self.trace = (root / "mcp.ndjson").open("w", encoding="utf-8")
        self.sequence = 0
        self.buffer = b""
        self.handshake = self.rpc("initialize", {
            "protocolVersion": "2024-11-05", "capabilities": {},
            "clientInfo": {"name": "maestro-evaluation", "version": "1.0"},
        })
        self.rpc("notifications/initialized", notification=True)
        self.tools = self.rpc("tools/list")
        self.api = self.call("describe_api")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.process.kill()
        self.process.communicate()
        self.trace.close()
        self.stderr.close()

    def rpc(self, method, params=None, notification=False):
        import os
        import time

        self.sequence += 1
        request = {"jsonrpc": "2.0", "method": method}
        if not notification:
            request["id"] = self.sequence
        if params is not None:
            request["params"] = params
        self.process.stdin.write((json.dumps(request) + "\n").encode())
        self.process.stdin.flush()
        if notification:
            return None
        deadline = time.monotonic() + self.limit
        while b"\n" not in self.buffer:
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not select.select([self.process.stdout], [], [], remaining)[0]:
                raise TimeoutError(method)
            chunk = os.read(self.process.stdout.fileno(), 65536)
            if not chunk:
                raise RuntimeError(f"MCP closed during {method}")
            self.buffer += chunk
        line, self.buffer = self.buffer.split(b"\n", 1)
        response = json.loads(line)
        assert response["id"] == self.sequence, response
        # Large SVGs and snapshots are saved separately by their callers.
        self.trace.write(json.dumps({"request": request, "error": response.get("error"),
                                     "response_bytes": len(line)}) + "\n")
        return response["result"]

    def call(self, name, allow_error=False, **args):
        reply = self.rpc("tools/call", {"name": name, "arguments": args})
        if reply.get("isError") and not allow_error:
            raise RuntimeError(reply["content"][0]["text"])
        item = reply["content"][-1] if name == "render_page" else reply["content"][0]
        if item["type"] != "text":
            return item
        try:
            return json.loads(item["text"])
        except json.JSONDecodeError:
            return item["text"]

    def script(self, score_id, code, read_only=True, **kwargs):
        return self.call("run_script", score_id=score_id, code=code,
                         read_only=read_only, **kwargs)

    def cli(self, *args):
        command = [str(self.binary), *map(str, args)]
        result = subprocess.run(command, cwd=self.root, timeout=self.limit,
                                capture_output=True, text=True)
        with (self.root / "cli.ndjson").open("a", encoding="utf-8") as log:
            log.write(json.dumps({"command": command, "exit": result.returncode,
                                  "stdout": result.stdout, "stderr": result.stderr}) + "\n")
        result.check_returncode()
        return result.stdout


def snapshot(engine, sid):
    response = engine.script(sid, """
local model=score:raw()
model.saved=nil
local entries, staves, measures={},{},{}
for s in eachstaff(score) do
  staves[#staves+1]=s:raw()
  for m in each(s.measures) do measures[#measures+1]=m:raw() end
end
for e in score:entries() do
  local notes={}
  for n in each(e.notes) do notes[#notes+1]=n:raw() end
  entries[#entries+1]={m=e.measure.number,s=e.staff.number,l=e.layer,tick=e.tick,
                       duration=e.duration, raw=e:raw(),notes=notes}
end
return {score=model,entries=entries,staves=staves,measures=measures}
""")
    return response["values"][0]


def render(engine, sid, root, page):
    import base64

    result = engine.call("render_page", score_id=sid, page=page)
    if isinstance(result, str):
        svg = result
    elif "data" in result:
        svg = base64.b64decode(result["data"]).decode()
    else:
        svg = result["svg"]
    ET.fromstring(svg)
    (root / f"page-{page:03}.svg").write_text(svg, encoding="utf-8")
    return len(svg)


def engine_case(binary, root):
    fixture = Path(__file__).with_name("fixtures") / "01-four-notes.musicxml"
    source = root / fixture.name
    source.write_bytes(fixture.read_bytes())
    original_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    with Engine(binary, root) as engine:
        (root / "api.lua").write_text(engine.cli("api", "--lua"), encoding="utf-8")
        engine.cli("version")
        engine.cli("--help")
        (root / "tools.json").write_text(json.dumps(engine.tools, indent=2))
        (root / "describe-api.txt").write_text(engine.api, encoding="utf-8")
        assert engine.handshake["serverInfo"]["name"] == "maestro-script"
        assert len(engine.tools["tools"]) == 8
        engine.cli("eval", "assert(score.measureCount == 1)", source, "-o", "native")
        expected = ["C4", "D4", "E4", "G4"]
        pitches = "local t={}; for e in score:entries() do t[#t+1]=e.notes[1].name end; return t"
        cli_check = 'local t={"C4","D4","E4","G4"}; local i=0; for e in score:entries() do i=i+1; assert(e.notes[1].name==t[i]); print(t[i]) end; assert(i==#t)'
        engine.cli("eval", cli_check, root / "native/01-four-notes.maestro")
        sid = engine.call("open_score", path="native/01-four-notes.maestro")["score_id"]
        before = snapshot(engine, sid)
        assert engine.script(sid, pitches)["values"] == [expected]
        change = 'for e in score:entries() do if e.notes[1].name=="D4" then e.notes[1].name="F4"; return end end; error("target missing")'
        engine.script(sid, change)
        assert snapshot(engine, sid) == before
        engine.script(sid, change, read_only=False)
        after = snapshot(engine, sid)
        assert engine.script(sid, pitches)["values"] == [["C4", "F4", "E4", "G4"]]
        engine.call("save_score", score_id=sid, path="changed.maestro")
        reopened = engine.call("open_score", path="changed.maestro")["score_id"]
        assert snapshot(engine, reopened) == after
        engine.call("save_score", score_id=sid, path="changed.musicxml")
        exported = ET.parse(root / "changed.musicxml")
        assert [p.findtext("step") + p.findtext("octave") for p in exported.findall(".//pitch")] == ["C4", "F4", "E4", "G4"]
        engine.call("undo", score_id=sid)
        assert snapshot(engine, sid) == before
        assert hashlib.sha256(source.read_bytes()).hexdigest() == original_hash
        for label, model in [("before", before), ("after", after)]:
            (root / f"{label}.json").write_text(json.dumps(model, indent=2, sort_keys=True))
        print(json.dumps({"pitches": expected, "changed": ["C4", "F4", "E4", "G4"],
                          "read_only": "PASS", "undo": "PASS", "reopen": "PASS",
                          "musicxml": "PASS", "svg_chars": render(engine, sid, root, 1)}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="maestro-01-") as directory:
        engine_case(args.binary.resolve(), Path(directory))
