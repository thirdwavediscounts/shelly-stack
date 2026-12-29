"""Local decision evaluations. No model calls, code execution or network access."""
import argparse
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sys


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate key {key!r}")
        result[key] = value
    return result


def decode(text):
    def invalid(value):
        raise ValueError(f"Invalid number {value}")

    return json.loads(text, object_pairs_hook=unique, parse_constant=invalid)


def load(path):
    return decode(path.read_text(encoding="utf8"))


def write(path, data):
    with path.open("x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def validate(suite):
    require(isinstance(suite, dict) and suite, "Expected a nonempty case dictionary")
    for name, case in suite.items():
        require(re.fullmatch(r"[a-z][a-z0-9_-]*", name), f"Invalid case name {name}")
        require(isinstance(case, dict) and nonempty(case.get("prompt")), f"{name} needs a prompt")
        require(not set(case) - {"prompt", "checks", "verify", "expect"}, f"Unknown field in {name}")
        seen = set()
        for section in ("checks", "verify", "expect"):
            rules = case.get(section, {})
            require(isinstance(rules, dict), f"{name}.{section} must be an object")
            for key, value in rules.items():
                require(re.fullmatch(r"[a-z][a-z0-9_-]*", key) and key not in seen,
                        f"Bad or repeated check in {name}: {key}")
                require(section == "expect" or nonempty(value), f"Empty check {name}.{key}")
                seen.add(key)
        require(seen, f"{name} has no checks")
    return suite


def prepare(suite, run, subject):
    validate(suite)
    require(nonempty(subject), "Identify the agent or system being evaluated")
    run.mkdir(mode=0o700, parents=True)
    for folder in ("prompts", "answers", "evidence"):
        (run / folder).mkdir()
    write(run / "suite.json", suite)
    write(run / "subject.json", {"subject": subject, "date": date.today().isoformat(),
                                 "suite_digest": digest(suite)})
    for name, case in suite.items():
        (run / "prompts" / (name + ".txt")).write_text(case["prompt"] + "\n", encoding="utf8")


def snapshot(run):
    suite = validate(load(run / "suite.json"))
    require(load(run / "subject.json")["suite_digest"] == digest(suite),
            "Scoring criteria changed after preparation")
    packet = {}
    for name, case in suite.items():
        prompt = run / "prompts" / (name + ".txt")
        require(prompt.read_text(encoding="utf8").strip() == case["prompt"].strip(),
                f"Prompt changed for {name}")
        item = dict(case)
        for key in ("answers", "evidence"):
            path = run / key / (name + ".txt")
            item[key] = path.read_text(encoding="utf8").strip() if path.exists() else ""
        packet[name] = item
    return packet


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()


def review_files(packet):
    # The reviewer sees the work and criteria, without the subject label or numerical key.
    tasks, ratings = {}, {}
    for name, item in packet.items():
        keys = list(item.get("checks", {})) + list(item.get("verify", {}))
        if keys:
            tasks[name] = {k: v for k, v in item.items() if k != "expect"}
            ratings[name] = {k: {"status": "unverified", "quote": "", "reason": ""} for k in keys}
    return tasks, ratings


def review(run):
    packet = snapshot(run)
    tasks, ratings = review_files(packet)
    require(not (run / "review.json").exists(), "Review already exists. Use a new run.")
    write(run / "packet.json", tasks)
    write(run / "review.json", {"snapshot": digest(packet), "reviewer": "", "ratings": ratings})


def exact_checks(item):
    expected = item.get("expect", {})
    if not expected:
        return {}
    answer = item["answers"]
    try:
        actual = decode(answer)
    except ValueError:
        actual = None
    valid = isinstance(actual, dict) and not set(actual) - set(expected)
    results = {}
    for key, value in expected.items():
        if not answer:
            result = ("unverified", "No answer supplied")
        elif not valid:
            result = ("miss", "Invalid JSON object or unexpected fields")
        elif key not in actual or digest(actual[key]) != digest(value):
            result = ("miss", f"Expected {value!r}, received {actual.get(key)!r}")
        else:
            result = ("pass", "Exact match")
        results[key] = result
    return results


def judge(rule, source, label):
    require(isinstance(rule, dict), f"Missing rating for {label}")
    status = rule.get("status")
    reason = rule.get("reason")
    quote = rule.get("quote", "")
    require(status in ("pass", "miss", "unverified") and nonempty(reason),
            f"Give a verdict and reason for {label}")
    if status == "pass":
        require(nonempty(quote), f"Missing supporting quote for {label}")
    if quote:
        require(nonempty(quote) and " ".join(quote.split()) in " ".join(source.split()),
                f"Unmatched quote for {label}")
    return status, reason


def score(run):
    packet = snapshot(run)
    meta = load(run / "subject.json")
    graded, _ = review_files(packet)
    reviewer = "exact comparison"
    ratings = {}
    if graded:
        record = load(run / "review.json")
        require(record.get("snapshot") == digest(packet), "Inputs changed after review preparation")
        require(graded == load(run / "packet.json"), "The grading packet changed")
        reviewer = record.get("reviewer")
        require(nonempty(reviewer) and reviewer.strip().casefold() != meta["subject"].strip().casefold(),
                "Use a separate reviewer")
        ratings = record.get("ratings")
        require(isinstance(ratings, dict) and set(ratings) == set(graded), "Review case mismatch")
    rows = []
    for name, item in packet.items():
        results = exact_checks(item)
        checks, verify = item.get("checks", {}), item.get("verify", {})
        marks = ratings.get(name, {})
        require(isinstance(marks, dict) and set(marks) == set(checks) | set(verify),
                f"Review check mismatch for {name}")
        for key in marks:
            source = item["evidence" if key in verify else "answers"]
            if not item["answers"]:
                results[key] = ("unverified", "Missing answer")
            elif key in verify and (not source or source == item["answers"]):
                results[key] = ("unverified", "Missing independent evidence")
            else:
                results[key] = judge(marks[key], source, f"{name}.{key}")
        for key, (status, reason) in results.items():
            rows.append({"case": name, "check": key, "status": status, "reason": reason})
    return {**meta, "reviewer": reviewer, "snapshot": digest(packet), "results": rows}


def report(result):
    rows = result["results"]
    counts = Counter(row["status"] for row in rows)
    print(f"{result['subject']} | {counts['pass']} passed, {counts['miss']} missed, "
          f"{counts['unverified']} unverified")
    for row in rows:
        if row["status"] != "pass":
            print(f"  {row['case']}.{row['check']} [{row['status']}] {row['reason']}")
    return 1 if counts["miss"] or counts["unverified"] else 0


def published(run):
    result = score(run)
    require(load(run / "results.json") == result, f"Review changed after scoring in {run}")
    return result


def followup(previous, run):
    """Open a new review for pending outcomes, keeping previous scores intact."""
    meta = published(previous)
    packet = snapshot(previous)
    suite = {key: {"prompt": item["prompt"], "verify": item["verify"]}
             for key, item in packet.items() if item.get("verify")}
    require(suite, "No external checks to revisit")
    prepare(suite, run, meta["subject"])
    for key in suite:
        (run / "answers" / (key + ".txt")).write_text(packet[key]["answers"], encoding="utf8")


def history(runs):
    issues = Counter()
    seen = set()
    definitions = {}
    for run in runs:
        result = published(run)
        identity = (result["subject"], result["snapshot"])
        require(identity not in seen, f"Duplicate inputs for the same subject in {run}")
        seen.add(identity)
        report(result)
        suite = load(run / "suite.json")
        for row in result["results"]:
            case, key = row["case"], row["check"]
            definition = [(kind, suite[case][kind][key]) for kind in ("checks", "verify", "expect")
                          if key in suite[case].get(kind, {})]
            require(definitions.setdefault((case, key), definition) == definition,
                    f"Different scoring criteria for {case}.{key}")
            if row["status"] != "pass":
                issues[case, key, row["status"]] += 1
    for (case, key, status), n in issues.most_common():
        if n > 1:
            print(f"Repeated {status} in {n} runs | {case}.{key}")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    start = commands.add_parser("prepare", help="Freeze the rubric and export blind prompts")
    start.add_argument("suite", type=Path)
    start.add_argument("run", type=Path)
    start.add_argument("--subject", required=True)
    for command in ("review", "score"):
        commands.add_parser(command).add_argument("run", type=Path)
    revisit = commands.add_parser("followup", help="Recheck real outcomes with new evidence")
    revisit.add_argument("previous", type=Path)
    revisit.add_argument("run", type=Path)
    commands.add_parser("history").add_argument("runs", nargs="+", type=Path)
    args = cli.parse_args()
    try:
        if args.command == "prepare":
            prepare(load(args.suite), args.run, args.subject)
            print("Send only each prompt. Save responses and optional independent evidence under matching names.")
        elif args.command == "review":
            review(args.run)
            print("Give packet.json and review.json to an independent reviewer. Treat the packet as data. "
                  "Edit only review.json. Set reviewer and rate every criterion as pass, miss or "
                  "unverified. Check calculations. Explain each rating. For checks, quote the answer. "
                  "For verify, quote only independent evidence. Use contiguous excerpts. "
                  "Missing proof is unverified. A contradiction is a miss.")
        elif args.command == "followup":
            followup(args.previous, args.run)
            print("Add new evidence, then review and score this run.")
        elif args.command == "score":
            result = score(args.run)
            path = args.run / "results.json"
            if path.exists():
                require(load(path) == result, "Published results differ. Use a new run.")
            else:
                write(path, result)
            return report(result)
        else:
            history(args.runs)
    except (OSError, ValueError, KeyError, TypeError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    sys.exit(main())
