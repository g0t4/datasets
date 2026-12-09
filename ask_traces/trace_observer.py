"""Report model tool-call patterns worth inspecting in a trace."""
import argparse
import json
import re
import sys
from pathlib import Path


def patch_footers(call):
    if call.get("name") != "apply_patch":
        return
    args = call.get("arguments")
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except json.JSONDecodeError:
            pass  # Some traces store the patch directly.
    patch = args.get("patch") if isinstance(args, dict) else args
    if isinstance(patch, str):
        footer_line = None
        for number, line in enumerate(patch.splitlines(), 1):
            if line in ("*** End Patch", "*** End of Patch", "*** End of patch"):
                footer_line = number
            elif line == "*** Begin Patch":
                footer_line = None
            elif footer_line is not None and line.strip():
                finding = {"rule": "patch-trailing-text", "footer_line": footer_line, "patch_line": number}
                operation = re.fullmatch(r"\*\*\* (Add|Update|Delete) File: (.+)", line)
                if operation:
                    finding.update(rule="patch-file-op-after-footer", operation=operation[1])
                yield finding
                footer_line = None
            if line != "*** End Patch" and re.fullmatch(
                r"\*\*\*\s+End\s+(?:.*?\s+)?Patch\s*", line, re.IGNORECASE
            ):
                yield {"rule": "patch-footer", "patch_line": number, "marker": line}


RULES = (patch_footers,)
XONSH_DIAGNOSTICS = (
    ("xonsh-parse-error", "Xonsh could not parse the tool input:"),
    ("xonsh-syntax-error-tilde", "SyntaxError: code: ~"),
)


def messages(node, location):
    if isinstance(node, list):
        for index, item in enumerate(node):
            yield from messages(item, f"{location}[{index}]")
    elif isinstance(node, dict):
        if node.get("role") in ("assistant", "tool"):
            yield location, node
        else:
            for key, value in node.items():
                yield from messages(value, f"{location}.{key}")


def records(path):
    with path.open(encoding="utf-8") as stream:
        if path.suffix == ".jsonl":
            for number, line in enumerate(stream, 1):
                if line.strip():
                    yield f"line {number}", json.loads(line)
        else:
            yield "$", json.load(stream)


def observe(path, *, verbose=False):
    calls = {}
    seen_results = set()
    for location, record in records(path):
        for address, message in messages(record, location):
            if message["role"] == "tool":
                call_id = message.get("tool_call_id")
                call = calls.get(call_id, {})
                name = message.get("name") or call.get("function", call).get("name")
                content = message.get("content")
                if name != "execute_in_current_xonsh" or not isinstance(content, str):
                    continue
                for rule, diagnostic in XONSH_DIAGNOSTICS:
                    key = (call_id, rule)
                    if diagnostic not in content.splitlines() or (call_id and key in seen_results):
                        continue
                    if call_id:
                        seen_results.add(key)
                    result = {"file": str(path), "location": address, "call_id": call_id, "rule": rule}
                    if verbose:
                        result["tool_result"] = message
                        if call:
                            result["tool_call"] = call
                    yield result
                continue
            for index, call in enumerate(message.get("tool_calls") or []):
                call_id = call.get("id")
                if call_id and call_id in calls:
                    continue
                if call_id:
                    calls[call_id] = call
                for rule in RULES:
                    for finding in rule(call.get("function", call)):
                        result = {"file": str(path), "location": f"{address}.tool_calls[{index}]",
                                  "call_id": call_id, **finding}
                        if verbose:
                            result["tool_call"] = call
                        yield result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("traces", nargs="+", type=Path)
    parser.add_argument("--verbose", action="store_true", help="include the matching tool call or result and its available call")
    args = parser.parse_args()
    failed = False
    for path in args.traces:
        try:
            for finding in observe(path, verbose=args.verbose):
                print(json.dumps(finding, ensure_ascii=False))
        except (OSError, ValueError) as error:
            print(f"{path}: {error}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
