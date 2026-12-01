"""Read-only real-host diagnostic. No provider requests or score writes."""
import argparse
import json
import sys
import maestro_analyse as api
import workflows
import workspace

DIAGNOSTIC_VERSION = "0.1.0"

def inspect(path="", score_id=None):
    report = {"diagnostic_version": DIAGNOSTIC_VERSION, "app_version": api.VERSION,
              "status": "error", "checks": {}, "write_test": "not_run"}
    client = None
    try:
        client = api.mcp_for_app(path)
        init, tools = client.connect()
        report["server"] = init.get("serverInfo", {})
        report["tools"] = sorted(t["name"] for t in tools if "name" in t)
        workflows.check_schema(tools)
        description = client.tool("describe_api", {})
        report["checks"]["schema"] = "passed"
        options = api.open_score_options(client.tool("list_open_scores", {}))
        report["open_score_count"] = len(options)
        if not score_id:
            report["scores"] = options
            report["status"] = "select_score"
            return report
        if score_id not in {o["score_id"] for o in options}:
            raise ValueError("Selected score is not open")
        snapshots = []
        for _ in range(2):
            result = client.tool("run_script", {"score_id": score_id,
                "code": workspace.read_lua("all"), "read_only": True})
            snapshots.append(workspace.validate_source(workspace.parse_tool_result(result)))
        first, second = snapshots
        if first["guard"] != second["guard"]:
            raise ValueError("Score changed between reads; retry only after checking host")
        report["checks"]["snapshot"] = "passed"
        report["checks"]["stable_guard"] = "passed"
        report["measure_count"] = first["measure_count"]
        report["staff_count"] = len(first["staves"])
        report["entry_count"] = len(workspace.entries(first))
        # Text mentions are discovery hints, not proof of executable capability.
        corpus = json.dumps(description, ensure_ascii=False).lower()
        report["api_mentions"] = {name: name.lower() in corpus for name in
            ("raw", "replace", "layout", "counterpoint", "fugue", "voice leading")}
        report["status"] = "read_only_passed"
    except Exception as exc:
        report["error"] = str(exc)
    finally:
        if client is not None:
            client.close()
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--maestro", default="")
    parser.add_argument("--score-id")
    args = parser.parse_args()
    report = inspect(args.maestro, args.score_id)
    print(json.dumps(report, ensure_ascii=True, indent=2))
    return 0 if report["status"] == "read_only_passed" else 2

if __name__ == "__main__":
    sys.exit(main())
