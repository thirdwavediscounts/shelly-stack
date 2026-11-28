import json
import re
import shlex
import sys

from sql_approval import check

IDENT = r'[\w."]+'
KINDS = r"DATABASE|ROLE|MATERIALIZED VIEW|VIEW|FUNCTION|INDEX|SCHEMA|TRIGGER|POLICY|TYPE|SEQUENCE|EXTENSION|PROCEDURE"


def names(text: str) -> str:
    parts = [p.strip().replace('"', "") for p in re.split(r"\s*,\s*", text) if p.strip()]
    return ", ".join(parts)


def strip_for_scan(sql: str) -> tuple[list[str], list[str]]:
    """Split SQL on top-level semicolons outside comments/strings and collect DO block bodies."""
    stmts: list[str] = []
    do_bodies: list[str] = []
    buf: list[str] = []
    i = 0
    n = len(sql)
    while i < n:
        c = sql[i]
        nxt = sql[i + 1] if i + 1 < n else ""
        if c == "-" and nxt == "-":
            end = sql.find("\n", i)
            i = n if end == -1 else end
            buf.append(" ")
        elif c == "/" and nxt == "*":
            end = sql.find("*/", i + 2)
            i = n if end == -1 else end + 2
            buf.append(" ")
        elif c == "'":
            backslash = i > 0 and sql[i - 1] in ("e", "E") and (i < 2 or not sql[i - 2].isalnum())
            start = i
            i += 1
            while i < n:
                if backslash and sql[i] == "\\":
                    i += 2
                elif sql[i] == "'" and i + 1 < n and sql[i + 1] == "'":
                    i += 2
                elif sql[i] == "'":
                    i += 1
                    break
                else:
                    i += 1
            buf.append(sql[start:i])
        elif c == '"':
            end = sql.find('"', i + 1)
            end = n if end == -1 else end + 1
            buf.append(sql[i:end])
            i = end
        elif c == "$":
            m = re.match(r"\$(?:[A-Za-z_]\w*)?\$", sql[i:])
            if m:
                tag = m.group(0)
                end = sql.find(tag, i + len(tag))
                body = sql[i + len(tag):n if end == -1 else end]
                prefix = "".join(buf)
                if re.search(r"\bDO\s+(?:LANGUAGE\s+\S+\s+)?$", prefix, re.I):
                    do_bodies.append(body)
                buf.append(" $$ ")
                i = n if end == -1 else end + len(tag)
            else:
                buf.append(c)
                i += 1
        elif c == ";":
            stmt = "".join(buf).strip()
            if stmt:
                stmts.append(stmt)
            buf = []
            i += 1
        else:
            buf.append(c)
            i += 1
    tail = "".join(buf).strip()
    if tail:
        stmts.append(tail)
    return stmts, do_bodies


def blank_quotes(statement: str) -> str:
    return re.sub(r"'(?:''|[^'])*'", "''", statement)


def describe(statement: str) -> str | None:
    s = " ".join(statement.split())
    masked = " ".join(blank_quotes(statement).split())
    m = re.match(rf"DROP TABLE (?:IF EXISTS )?((?:{IDENT}\s*,\s*)*{IDENT})", s, re.I)
    if m:
        tables = names(m.group(1))
        if "," in tables:
            return f"permanently delete the tables {tables} and all their rows"
        return f"permanently delete the table {tables} and all its rows"
    m = re.match(rf"DROP ({KINDS}) (?:IF EXISTS )?({IDENT})(.*)", s, re.I)
    if m:
        kind, name, rest = m.group(1).lower(), m.group(2).replace('"', ""), m.group(3)
        extra = " and everything that depends on it" if re.search(r"\bCASCADE\b", rest, re.I) else ""
        if kind == "schema":
            extra = " and every table and row in it" if extra else ""
        return f"delete the {kind} {name}{extra}"
    m = re.match(rf"TRUNCATE (?:TABLE )?(?:ONLY )?((?:{IDENT}\s*,\s*)*{IDENT})", s, re.I)
    if m:
        return f"delete every row in {names(m.group(1))}"
    m = re.match(rf"DELETE FROM (?:ONLY )?({IDENT})(?:\s+(?:AS\s+)?\w+)?(?:\s+WHERE (.+?))?(?:\s+RETURNING .*)?$", s, re.I)
    if m:
        table = m.group(1).replace('"', "")
        if m.group(2):
            return f"delete the rows in {table} where {m.group(2)}"
        return f"delete every row in {table}"
    m = re.match(rf"UPDATE (?:ONLY )?({IDENT})\b", masked, re.I)
    if m and re.search(r"\bSET\b", masked, re.I) and not re.search(r"\bWHERE\b", masked, re.I):
        table = m.group(1).replace('"', "")
        return f"overwrite every row in {table}"
    if re.match(r"WITH\b", masked, re.I):
        cte_found = []
        for dm in re.finditer(rf"\bDELETE FROM (?:ONLY )?({IDENT})", masked, re.I):
            cte_found.append(f"delete rows in {dm.group(1).replace('\"', '')}")
        for um in re.finditer(rf"\bUPDATE (?:ONLY )?({IDENT})\b[^)]*\bSET\b", masked, re.I):
            if not re.search(r"\bWHERE\b", um.group(0), re.I):
                cte_found.append(f"overwrite rows in {um.group(1).replace('\"', '')}")
        if cte_found:
            return ", and ".join(dict.fromkeys(cte_found))
    m = re.match(rf"ALTER TABLE (?:IF EXISTS )?(?:ONLY )?({IDENT}) (.*)", s, re.I)
    if m:
        table, rest = m.group(1).replace('"', ""), m.group(2)
        found = []
        for c in re.findall(rf"DROP CONSTRAINT (?:IF EXISTS )?({IDENT})", rest, re.I):
            found.append(f"remove the rule {c} from {table}")
        rest = re.sub(rf"DROP CONSTRAINT (?:IF EXISTS )?{IDENT}", "", rest, flags=re.I)
        for c in re.findall(rf"DROP (?:COLUMN )?(?:IF EXISTS )?({IDENT})", rest, re.I):
            found.append(f"delete the column {c} and its data from {table}")
        return ", and ".join(found) or None
    if re.match(r"DO\s+(?:LANGUAGE\s+\S+\s+)?(?:\$\$|'')", masked, re.I):
        return "run an anonymous SQL block"
    return None


def read(path: str) -> str:
    try:
        with open(path) as f:
            return f.read()
    except OSError:
        return ""


def piped_sql(cmd: str) -> list[str]:
    parts = re.split(r"\s*\|\s*", cmd)
    if len(parts) < 2 or not re.search(r"\bpsql\b", parts[-1]):
        return []
    upstream = parts[-2].strip()
    try:
        uargs = shlex.split(upstream)
    except ValueError:
        uargs = upstream.split()
    if not uargs:
        return []
    prog = uargs[0].rsplit("/", 1)[-1]
    if prog in ("echo", "printf"):
        return [" ".join(a for a in uargs[1:] if not a.startswith("-"))]
    if prog == "cat":
        return [read(a) for a in uargs[1:] if not a.startswith("-")]
    return []


def sql_from(event: dict) -> str | None:
    tool, data = event.get("tool_name", ""), event.get("tool_input", {})
    if tool.endswith(("_execute_sql", "_apply_migration")):
        return data.get("query", "")
    if tool != "Bash":
        return None
    cmd = data.get("command", "")
    if not re.search(r"\bpsql\b", cmd):
        return None
    psql_segment = re.split(r"\s*\|\s*", cmd)[-1]
    try:
        args = shlex.split(psql_segment)
    except ValueError:
        args = psql_segment.split()
    conn_args = [
        a for i, a in enumerate(args)
        if (i == 0 or args[i - 1] not in ("-c", "--command", "-f", "--file"))
        and not a.startswith(("--command=", "--file="))
    ]
    if any("STAGING" in a.upper() for a in conn_args):
        return None
    sql = [args[i + 1] for i, a in enumerate(args[:-1]) if a in ("-c", "--command")]
    sql += [a.split("=", 1)[1] for a in args if a.startswith("--command=")]
    files = [args[i + 1] for i, a in enumerate(args[:-1]) if a in ("-f", "--file")]
    files += [a.split("=", 1)[1] for a in args if a.startswith("--file=")]
    files += re.findall(r"<\s*([^\s;&|<>'\"]+)", psql_segment)
    heredoc = re.findall(r"<<-?\s*'?(\w+)'?\n(.*?)\n\1", cmd, re.S)
    return "\n".join(sql + piped_sql(cmd) + [read(f) for f in files] + [body for _, body in heredoc])


def main() -> None:
    event = json.load(sys.stdin)
    sql = sql_from(event)
    if not sql:
        return
    stmts, do_bodies = strip_for_scan(sql)
    found: list[str] = []
    for body in do_bodies:
        inner, _ = strip_for_scan(body)
        for s in inner:
            if d := describe(s.strip()):
                found.append(d)
    for s in stmts:
        d = describe(s.strip())
        if d == "run an anonymous SQL block" and found:
            continue
        if d:
            found.append(d)
    if not found:
        return
    sentence = "This will " + ", and ".join(dict.fromkeys(found)) + "."
    reason = check(event, sql, sentence) if "turn_id" in event else sentence
    if reason is None:
        return
    json.dump(
        {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny" if "turn_id" in event else "ask",
                "permissionDecisionReason": reason,
            }
        },
        sys.stdout,
    )


main()
