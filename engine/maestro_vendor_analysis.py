"""Run the locally supplied, Phase-II-verified Maestro analyses read-only."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys


SCRIPTS = {
    "Stimmführung und Harmonik": ("Check voice leading",
        "fd1d000d23f99d19e05cda7411672683c26025b734656e105ba790626aa839d9",
        {"hidden":True,"contrary":True,"chorale":True}),
    "Spezieskontrapunkt": ("Check species counterpoint",
        "06070e0d35e7ccda62aad9a94878a00f8ff81572d83065f415d157546987f008",
        {"species":"auto","cantus":"auto"}),
    "Fugenanalyse": ("Analyze the fugue",
        "ada8ccf390aa34af3eb6f7c04a0cfc366e0c9554de0e80c84560334291fe3946",
        {"style":"instrumental","dissonances":True}),
}


def script_dirs():
    local = os.environ.get("LOCALAPPDATA")
    if os.name == "nt" and local:
        return [Path(local)/"Maestro"/"Script"]
    if sys.platform=="darwin":
        return [Path.home()/"Library/Application Support/Maestro/Script"]
    return []


def sources(binary=None, directories=None):
    """Match installed vendor source, or the same resource embedded in the binary."""
    candidates=[]
    for directory in script_dirs() if directories is None else directories:
        for path in directory.glob("*/*.lua"):
            try:
                if path.stat().st_size<=100000:
                    candidates.append(path.read_bytes().strip())
            except OSError:
                continue
    if binary:
        try:
            path=Path(binary)
            if path.stat().st_size<=100_000_000:
                blob=path.read_bytes()
                for token in re.finditer(rb'--\[\[ maestro\n',blob):
                    end=blob.find(b'\0',token.start(),token.start()+100000)
                    if end!=-1:
                        candidates.append(blob[token.start():end])
        except OSError:
            pass
    return {sha256(value).hexdigest():value for value in candidates}


def analyze(client,score_id,binary=None):
    from maestro_analyse import UserError

    supplied=sources(binary)
    result=[]
    for name,(title,digest,options) in SCRIPTS.items():
        record={"name":name}
        result.append(record)
        if digest not in supplied:
            record.update(status="unavailable",message="Die in Phase II geprüfte Herstellerfassung wurde lokal nicht gefunden.")
            continue
        configuration=dict(options,color=False,clear=False)
        params="local params={"+",".join(k+"="+json.dumps(v) for k,v in configuration.items())+"}\n"
        marker=title
        try:
            reply=client.tool("run_script",{"code":params+supplied[digest].decode(),
                                           "score_id":score_id,"read_only":True})
            payload=json.loads(reply["content"][0]["text"])
            if payload.get("error"):
                raise ValueError(payload["error"]["message"])
            record.update(status="ok",output=payload.get("output",[]),script=marker)
        except (UserError, RuntimeError, ValueError, KeyError, TypeError, IndexError) as error:
            record.update(status="error",message=str(error))
    return result
