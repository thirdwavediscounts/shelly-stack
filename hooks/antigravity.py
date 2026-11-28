import importlib.util
import json
import re
import sys
from pathlib import Path

HOOKS_DIR = Path(__file__).resolve().parent
SQL_TOOLS = ("execute_sql", "apply_migration")
MCP_DIRECT = re.compile(r"^mcp_(.+)_(execute_sql|apply_migration)$")
PRE_TOOL_PASS = {"decision": "ask"}
STOP_PASS = {"decision": ""}


def load_hook(filename: str):
    spec = importlib.util.spec_from_file_location(filename.removesuffix(".py").replace("-", "_"), HOOKS_DIR / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def unwrap(value):
    if not isinstance(value, str):
        return value
    try:
        return json.loads(value)
    except ValueError:
        return value


def map_tool_call(event: dict) -> dict | None:
    if not isinstance(event, dict):
        raise ValueError("PreToolUse event must be a JSON object")
    call = event.get("toolCall")
    if not isinstance(call, dict):
        raise ValueError("Missing toolCall object")
    name = str(call.get("name") or "")
    args = unwrap(call.get("args"))
    if not isinstance(args, dict):
        raise ValueError("toolCall.args must be an object")
    cwd = str(event.get("cwd") or "")
    if name == "run_command":
        cmd = args.get("CommandLine") or args.get("command") or ""
        return {"tool_name": "Bash", "tool_input": {"command": str(cmd)}, "cwd": cwd}
    if name == "call_mcp_tool":
        server = str(unwrap(args.get("ServerName")) or "")
        tool = str(unwrap(args.get("ToolName")) or "")
        payload = unwrap(args.get("Arguments"))
    elif match := MCP_DIRECT.match(name):
        server, tool, payload = match.group(1), match.group(2), args
    else:
        return None
    if tool not in SQL_TOOLS:
        return None
    if not isinstance(payload, dict):
        raise ValueError("MCP tool arguments must be an object")
    return {"tool_name": f"mcp__{server}__{tool}", "tool_input": payload, "cwd": cwd}


def handle_pre_tool(event: dict) -> dict:
    mapped = map_tool_call(event)
    if not mapped:
        return PRE_TOOL_PASS
    _, reason = load_hook("destructive-sql.py").describe_event(mapped)
    if reason:
        return {"decision": "force_ask", "reason": reason}
    return PRE_TOOL_PASS


def turn_responses(path: str) -> list[dict]:
    records = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                records.append(json.loads(line))
            except ValueError:
                continue
    start = max(
        (i for i, r in enumerate(records) if r.get("type") == "USER_INPUT" and r.get("source") == "USER_EXPLICIT"),
        default=-1,
    )
    return [r for r in records[start + 1:] if r.get("type") == "PLANNER_RESPONSE"]


def handle_stop(event: dict) -> dict:
    if not isinstance(event, dict) or event.get("continuationActive"):
        return STOP_PASS
    term = event.get("terminationReason")
    if term and term != "NO_TOOL_CALL":
        return STOP_PASS
    path = event.get("transcriptPath")
    if not path:
        return STOP_PASS
    replies = turn_responses(path)
    if not any(r.get("tool_calls") for r in replies):
        return STOP_PASS
    texts = [r.get("content", "") for r in replies if isinstance(r.get("content"), str) and r.get("content").strip()]
    if not texts:
        return STOP_PASS
    reason = load_hook("status-line.py").check_reply(texts[-1])
    if reason:
        return {"decision": "continue", "reason": reason}
    return STOP_PASS


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "pre-tool":
        try:
            out = handle_pre_tool(json.load(sys.stdin))
        except Exception as err:
            out = {
                "decision": "force_ask",
                "reason": f"destructive-sql hook failed ({err}). Review the command before approving.",
            }
    elif mode == "stop":
        try:
            out = handle_stop(json.load(sys.stdin))
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            out = STOP_PASS
    else:
        out = {}
    json.dump(out, sys.stdout)


if __name__ == "__main__":
    main()
