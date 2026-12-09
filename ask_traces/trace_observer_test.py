import json
import subprocess
import sys
from pathlib import Path

from trace_observer import patch_footers


def message(patch):
    call = {"name": "apply_patch", "arguments": json.dumps({"patch": patch})}
    return {"role": "assistant", "tool_calls": [{"id": "1", "function": call}]}


def test_duplicate_and_multiple_blocks_are_quiet():
    patch = "*** Begin Patch\n*** Add File: a\n+*** End Patch\n+x\n*** End Patch\n*** End Patch\n\n*** Begin Patch\n*** Delete File: a\n*** End Patch\n"
    assert list(patch_footers(message(patch)["tool_calls"][0]["function"])) == []


def test_multiple_traces_report_trailing_text_once_per_footer(tmp_path):
    paths = [tmp_path / "first.json", tmp_path / "second.jsonl"]
    for path, footer in zip(paths, ["*** End Patch", "*** End of patch"]):
        path.write_text(json.dumps(message("*** Delete File: a\n" + footer + "\n\nextra\nmore")))
    output = subprocess.check_output([sys.executable, Path(__file__).with_name("trace_observer.py"), *paths], text=True)
    findings = [json.loads(line) for line in output.splitlines()]
    assert all("tool_call" not in finding for finding in findings)
    trailing = [f for f in findings if f["rule"] == "patch-trailing-text"]
    assert [(f["file"], f["footer_line"], f["patch_line"]) for f in trailing] == [
        (str(path), 2, 4) for path in paths
    ]
    assert [f["marker"] for f in findings if f["rule"] == "patch-footer"] == ["*** End of patch"]

def test_verbose_includes_only_matching_call(tmp_path):
    trace = tmp_path / "trace.json"
    record = message("*** End Patch\nextra")
    matching_call = record["tool_calls"][0]
    record["tool_calls"].append({"id": "2", "name": "run_bash", "arguments": {}})
    trace.write_text(json.dumps(record))
    output = subprocess.check_output(
        [sys.executable, Path(__file__).with_name("trace_observer.py"), "--verbose", trace], text=True
    )
    assert [json.loads(line)["tool_call"] for line in output.splitlines()] == [matching_call]


def test_file_operation_immediately_after_footer():
    for operation in ("Add", "Update", "Delete"):
        patch = f"*** End Patch\n\n*** {operation} File: a\n"
        assert list(patch_footers({"name": "apply_patch", "arguments": patch})) == [
            {"rule": "patch-file-op-after-footer", "footer_line": 1, "patch_line": 3, "operation": operation}
        ]


def test_xonsh_result_signals_are_independent_and_deduplicated(tmp_path):
    from trace_observer import observe

    header = "Xonsh could not parse the tool input:"
    tilde = "SyntaxError: code: ~"
    call = {"id": "1", "function": {"name": "execute_in_current_xonsh", "arguments": "{}"}}
    both = {"role": "tool", "tool_call_id": "1", "content": f"{header}\n  ^\n{tilde}"}
    results = [
        {"role": "assistant", "content": tilde, "tool_calls": [call]},
        both, both,
        {"role": "tool", "name": "execute_in_current_xonsh", "content": header + "\nSyntaxError: code: $PWD"},
        {"role": "tool", "name": "execute_in_current_xonsh", "content": tilde},
        {"role": "tool", "name": "execute_in_current_xonsh", "content": tilde + "/file"},
        {"role": "tool", "name": "run_bash", "content": tilde},
    ]
    trace = tmp_path / "trace.json"
    trace.write_text(json.dumps(results))
    findings = list(observe(trace, verbose=True))
    assert [f["rule"] for f in findings] == [
        "xonsh-parse-error", "xonsh-syntax-error-tilde", "xonsh-parse-error", "xonsh-syntax-error-tilde"
    ]
    assert findings[0]["tool_result"] == both
    assert findings[0]["tool_call"] == call
