"""Regression cases for native construction, guarded edits and music assessment."""
import json
import os
from pathlib import Path
import tempfile
import unittest

import composition
from maestro_analyse import MCPProbe
import score_intelligence as quality
import workspace


def example():
    return dict(title="N-tolen und Liedtext", composer="", key=[0,"major"], time=[4,4],
                tempo=90, staves=[dict(name="Sopran", clef="treble",
                    bars=[dict(voices=[[["8",[p+"5"]] for p in "CDEFGABCD"]+[["h",["G5"]]]],
                      tuplets=[dict(voice=1,start=1,count=9,ratio=[3,2])]+[
                         dict(voice=1,start=i,count=3,ratio=[3,2],level=2) for i in (1,4,7)])],
                    lyrics=[[1,1,1,"Blü",True],[1,2,1,"te",False]])])


class ScoreQuality(unittest.TestCase):
    def test_octave_repair_preserves_expression_and_unrelated_voices(self):
        score=example()
        score["staves"][0].update(name="Klavier",lyrics=[])
        score["staves"][0]["bars"][0]["voices"][0][2][1]=["E8"]
        score=composition.validate(score)
        changed,report=quality.review_draft(score)
        self.assertEqual([(x["before"],x["after"]) for x in report["corrections"]],[("E8","E5")])
        self.assertEqual(score["staves"][0]["bars"][0]["voices"][0][2][1],["E8"])
        self.assertEqual(composition.validate(changed),changed)

    @unittest.skipUnless(os.environ.get("MAESTRO_SCRIPT_TEST"),"Hersteller-CLI nicht konfiguriert")
    def test_native_write_save_reopen_and_undo(self):
        binary=Path(os.environ["MAESTRO_SCRIPT_TEST"]).resolve()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"blank.maestro").write_text(json.dumps({
                 "title":"Leer","composer":"","tempo":90,"key":{"fifths":0},"time":{"beats":4,"beatType":4},
                 "playbackStyle":"literal","staves":[{"id":"F4EF03EE-92B4-4859-9B61-C9AAB70FC551",
                 "name":"Leer","clef":"treble","family":"keyboards","midiProgram":0,
                 "measures":[{"layers":[]}]}]}))
            client=MCPProbe([str(binary),"mcp","--root",tmp])
            def content(name,args):
                return json.loads(client.tool(name,args)["content"][0]["text"])
            try:
                client.connect()
                client.tool("describe_api",{})
                sid=content("open_score",{"path":"blank.maestro"})["score_id"]
                args={"score_id":sid,"code":workspace.score_lua(example(),"compose"),"read_only":True}
                self.assertIn("WORKSPACE_APPLIED",str(client.tool("run_script",args)))
                probe=dict(args,code="return score.title")
                self.assertEqual(content("run_script",probe)["values"],["Leer"])
                self.assertIn("WORKSPACE_APPLIED",str(client.tool("run_script",dict(args,read_only=False))))
                client.tool("save_score",{"score_id":sid,"path":"created.maestro"})
                after=content("open_score",{"path":"created.maestro"})["score_id"]
                result=workspace.parse_tool_result(client.tool("run_script",dict(args,score_id=after,
                                                              code=workspace.read_lua("all"))))
                events=workspace.entries(result)
                self.assertEqual([x["tick"] for x in events],[0,213,427,640,853,1067,1280,1493,1707,1920])
                self.assertEqual(events[0]["raw"]["lyrics"][0]["text"],"Blü")
                self.assertEqual(sum("innerTuplet" in e["raw"] for e in events),9)
                self.assertEqual(quality.assess_native(result)["entry_count"],10)
                import maestro_vendor_analysis
                vendor=maestro_vendor_analysis.analyze(client,after,binary)
                self.assertEqual([x["status"] for x in vendor],["ok"]*3)
                code="""score.staves[1].name='Klavier'
local m=score.staves[1].measures[1]
m:layer(1)[3].notes[1].name='E8'"""
                client.tool("run_script",dict(args,score_id=after,code=code,read_only=False))
                source=workspace.parse_tool_result(client.tool("run_script",dict(
                    args,score_id=after,code=workspace.read_lua("all"))))
                source["scope"]="selection"
                source["selected_ids"]=[workspace.entries(source)[2]["id"]]
                plan=quality.plan_native(source)
                self.assertEqual([(x["before"],x["after"]) for x in plan],[("E8","E5")])
                transaction=quality.native_revision_lua(source,plan)
                patched=client.tool("run_script",dict(args,score_id=after,code=transaction,read_only=False))
                self.assertIn("WORKSPACE_APPLIED",str(patched))
                replay=content("run_script",dict(args,score_id=after,code=transaction,read_only=False))
                self.assertIn("error",replay)
                self.assertEqual(replay["changes"],0)

                client.tool("undo",{"score_id":sid})
                self.assertEqual(content("run_script",probe)["values"],["Leer"])
            finally:
                client.close()
