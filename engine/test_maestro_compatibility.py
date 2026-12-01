import copy
import unittest
from unittest.mock import patch, MagicMock
import maestro_compatibility as diagnostic

class CompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.client = MagicMock()
        self.client.connect.return_value = ({"serverInfo": {"version": "fixture"}}, [
            {"name": "run_script", "inputSchema": {"properties": {
                "code": {"type": "string"}, "score_id": {"type": "string"},
                "read_only": {"type": "boolean"}}}}])
        self.snapshot = {"format": "maestro-workspace-1", "guard": "original",
            "measure_count": 1, "selected_ids": [], "staves": [
                {"measures": [{"entries": []}]}]}
        self.client.tool.side_effect = lambda name, args: {
            "describe_api": {"text": "raw replace"},
            "list_open_scores": {"score_id": "test", "title": "Fixture"},
            "run_script": {}}[name]
        for target, kwargs in [
            ("api.mcp_for_app", {"return_value": self.client}),
            ("workspace.parse_tool_result", {"side_effect": lambda _: copy.deepcopy(self.snapshot)})]:
            p = patch.object(diagnostic.api if target.startswith("api.") else diagnostic.workspace,
                             target.split(".")[1], **kwargs)
            p.start()
            self.addCleanup(p.stop)

    def test_read_only(self):
        report = diagnostic.inspect(score_id="test")
        self.assertEqual(report["status"], "read_only_passed")
        self.assertEqual(report["write_test"], "not_run")
        scripts = [c.args[1] for c in self.client.tool.call_args_list if c.args[0] == "run_script"]
        self.assertEqual(len(scripts), 2)
        self.assertTrue(all(s["read_only"] is True for s in scripts))
        self.client.close.assert_called_once()

    def test_unknown_score(self):
        self.assertEqual(diagnostic.inspect(score_id="wrong")["status"], "error")
        self.assertFalse(any(c.args[0] == "run_script" for c in self.client.tool.call_args_list))

    def test_select_only(self):
        self.assertEqual(diagnostic.inspect()["status"], "select_score")

    def test_schema_mismatch(self):
        self.client.connect.return_value = ({}, [])
        self.assertEqual(diagnostic.inspect(score_id="test")["status"], "error")
        self.client.tool.assert_not_called()

    def test_changed_guard(self):
        other = copy.deepcopy(self.snapshot)
        other["guard"] = "changed"
        with patch.object(diagnostic.workspace, "parse_tool_result", side_effect=[self.snapshot, other]):
            self.assertEqual(diagnostic.inspect(score_id="test")["status"], "error")

if __name__ == "__main__":
    unittest.main()
