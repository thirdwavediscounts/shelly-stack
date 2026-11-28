import json
import re
import shlex
import sys
from pathlib import Path

from sql_approval import check

IDENT = r'[\w."]+'
KINDS = r"DATABASE|ROLE|MATERIALIZED VIEW|VIEW|FUNCTION|INDEX|SCHEMA|TRIGGER|POLICY|TYPE|SEQUENCE|EXTENSION|PROCEDURE"
EXPLAIN_PREFIX = re.compile(
    r"^EXPLAIN\s+(?:\([^)]*\)\s*)?(?:(?:ANALYZE|VERBOSE|COSTS|SETTINGS|GENERIC_PLAN|BUFFERS|WAL|TIMING|SUMMARY|MEMORY|FORMAT\s+\S+)\s+)*",
    re.I,
)
PIPE_SEPARATORS = {"|", "||", "&&", ";"}


def names(text: str) -> str:
    parts = [p.strip().replace('"', "") for p in re.split(r"\s*,\s*", text) if p.strip()]
    return ", ".join(parts)


def split_statements_and_do_bodies(sql: str) -> list[tuple[str, str, list[str]]]:
    stmts: list[tuple[str, str, list[str]]] = []
    raw_buf: list[str] = []
    masked_buf: list[str] = []
    do_bodies: list[str] = []
    i = 0
    n = len(sql)
    while i < n:
        c = sql[i]
        nxt = sql[i + 1] if i + 1 < n else ""
        if c == "-" and nxt == "-":
            end = sql.find("\n", i)
            i = n if end == -1 else end
            raw_buf.append(" ")
            masked_buf.append(" ")
        elif c == "/" and nxt == "*":
            end = sql.find("*/", i + 2)
            i = n if end == -1 else end + 2
            raw_buf.append(" ")
            masked_buf.append(" ")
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
            raw_buf.append(sql[start:i])
            masked_buf.append("''")
        elif c == '"':
            end = sql.find('"', i + 1)
            end = n if end == -1 else end + 1
            token = sql[i:end]
            raw_buf.append(token)
            masked_buf.append(token)
            i = end
        elif c == "$":
            m = re.match(r"\$(?:[A-Za-z_]\w*)?\$", sql[i:])
            if m:
                tag = m.group(0)
                end = sql.find(tag, i + len(tag))
                body = sql[i + len(tag):n if end == -1 else end]
                prefix = "".join(masked_buf)
                if re.search(r"\bDO\s+(?:LANGUAGE\s+\S+\s+)?$", prefix, re.I):
                    do_bodies.append(body)
                raw_buf.append(" $$ ")
                masked_buf.append(" $$ ")
                i = n if end == -1 else end + len(tag)
            else:
                raw_buf.append(c)
                masked_buf.append(c)
                i += 1
        elif c == ";":
            raw_stmt = "".join(raw_buf).strip()
            if raw_stmt:
                stmts.append((raw_stmt, "".join(masked_buf).strip(), do_bodies))
            raw_buf, masked_buf, do_bodies = [], [], []
            i += 1
        else:
            raw_buf.append(c)
            masked_buf.append(c)
            i += 1
    tail = "".join(raw_buf).strip()
    if tail:
        stmts.append((tail, "".join(masked_buf).strip(), do_bodies))
    return stmts


def strip_explain(text: str) -> str:
    return EXPLAIN_PREFIX.sub("", text, count=1).strip()


def describe(raw_statement: str, masked_statement: str) -> str | None:
    s = strip_explain(" ".join(raw_statement.split()))
    masked = strip_explain(" ".join(masked_statement.split()))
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
        for um in re.finditer(rf"\bUPDATE (?:ONLY )?({IDENT})\b[^)]*\bSET\b[^)]*", masked, re.I):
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


def describe_do_body(body: str) -> list[str]:
    found: list[str] = []
    for raw, masked, nested in split_statements_and_do_bodies(body):
        raw_clean = re.sub(r"^(?:DECLARE\b[\s\S]*?\b)?BEGIN\s+", "", raw, flags=re.I).strip()
        masked_clean = re.sub(r"^(?:DECLARE\b[\s\S]*?\b)?BEGIN\s+", "", masked, flags=re.I).strip()
        if d := describe(raw_clean, masked_clean):
            found.append(d)
        for nested_body in nested:
            found.extend(describe_do_body(nested_body))
    return found


def read(path: str, cwd: str = "") -> str:
    target = Path(path)
    if cwd and not target.is_absolute():
        target = Path(cwd) / target
    try:
        return target.read_text()
    except OSError:
        return ""


def tokenize_command(cmd: str) -> list[tuple[list[str], str | None]]:
    try:
        lexer = shlex.shlex(cmd, posix=True, punctuation_chars="|;&<>")
        lexer.whitespace = " \t\r\n"
        tokens = list(lexer)
    except ValueError:
        tokens = cmd.split()
    segments: list[tuple[list[str], str | None]] = []
    current: list[str] = []
    prev_sep: str | None = None
    for tok in tokens:
        if tok in PIPE_SEPARATORS:
            if current:
                segments.append((current, prev_sep))
                current = []
            prev_sep = tok
        else:
            current.append(tok)
    if current:
        segments.append((current, prev_sep))
    return segments


def segment_psql_start(args: list[str]) -> int | None:
    for i, tok in enumerate(args):
        if Path(tok).name == "psql":
            return i
    return None


def upstream_sql(args: list[str], cwd: str = "") -> list[str]:
    if not args:
        return []
    prog = Path(args[0]).name
    if prog in ("echo", "printf"):
        return [" ".join(a for a in args[1:] if not a.startswith("-"))]
    if prog == "cat":
        return [read(a, cwd) for a in args[1:] if not a.startswith("-")]
    return []


def sql_from(event: dict) -> str | None:
    tool, data = event.get("tool_name", ""), event.get("tool_input", {})
    if tool.endswith(("_execute_sql", "_apply_migration")):
        if "staging" in tool.lower():
            return None
        return data.get("query", "")
    if tool != "Bash":
        return None
    cmd = data.get("command", "")
    if not re.search(r"\bpsql\b", cmd):
        return None
    cwd = str(event.get("cwd") or "")
    segments = tokenize_command(cmd)
    chunks: list[str] = []
    heredoc = re.findall(r"<<-?\s*'?(\w+)'?\n(.*?)\n\1", cmd, re.S)
    matched_non_staging = False
    for idx, (seg, prev_sep) in enumerate(segments):
        start = segment_psql_start(seg)
        if start is None:
            continue
        args = seg[start:]
        conn_args = [
            a for i, a in enumerate(args)
            if (i == 0 or args[i - 1] not in ("-c", "--command", "-f", "--file", "<"))
            and not a.startswith(("--command=", "--file="))
            and a != "<"
        ]
        if any("STAGING" in a.upper() for a in conn_args):
            continue
        matched_non_staging = True
        chunks.extend(args[i + 1] for i, a in enumerate(args[:-1]) if a in ("-c", "--command"))
        chunks.extend(a.split("=", 1)[1] for a in args if a.startswith("--command="))
        files = [args[i + 1] for i, a in enumerate(args[:-1]) if a in ("-f", "--file", "<")]
        files.extend(a.split("=", 1)[1] for a in args if a.startswith("--file="))
        chunks.extend(read(f, cwd) for f in files)
        if prev_sep == "|" and idx > 0:
            chunks.extend(upstream_sql(segments[idx - 1][0], cwd))
    if not matched_non_staging:
        return None
    chunks.extend(body for _, body in heredoc)
    return "\n".join(c for c in chunks if c)


def describe_event(event: dict) -> tuple[str | None, str | None]:
    sql = sql_from(event)
    if not sql:
        return None, None
    found: list[str] = []
    for raw, masked, do_bodies in split_statements_and_do_bodies(sql):
        if do_bodies:
            body_found = [d for body in do_bodies for d in describe_do_body(body)]
            if body_found:
                found.extend(body_found)
                continue
        if d := describe(raw, masked):
            found.append(d)
    if not found:
        return sql, None
    return sql, "This will " + ", and ".join(dict.fromkeys(found)) + "."


def main() -> None:
    event = json.load(sys.stdin)
    sql, sentence = describe_event(event)
    if not sentence:
        return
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


if __name__ == "__main__":
    main()
