"""Run learner code and tests. This file runs in the browser (Pyodide) and in this app's test suite.

Every public function returns a JSON string, which is easy to pass back to JavaScript.
"""

import ast
import builtins
import code as _code
import contextlib
import io
import json
import time
import traceback

MAX_OUTPUT = 20_000
_session: dict = {"__name__": "__main__"}
_console = _code.InteractiveConsole(_session, filename="<terminal>")


def _no_input(*_args, **_kwargs):
    raise RuntimeError("input() isn't available here: pass values as function arguments, or call your function in the terminal")


@contextlib.contextmanager
def _captured(out: io.StringIO):
    """Send print() and errors to `out`, and make input() explain itself, only while learner code runs."""
    original_input = builtins.input
    builtins.input = _no_input
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            yield
    finally:
        builtins.input = original_input


def _clip(text: str) -> str:
    return text if len(text) <= MAX_OUTPUT else text[:MAX_OUTPUT] + f"\n... output truncated ({len(text)} characters)"


def _user_traceback(filename: str) -> str:
    """The traceback without this runner's own frames, so learners see only their code."""
    lines = traceback.format_exc().splitlines()
    keep = [lines[0]]
    showing = False
    for line in lines[1:]:
        if line.startswith("  File "):
            showing = f'"{filename}"' in line or '"tests.py"' in line or "<terminal>" in line
        if showing or not line.startswith(" "):
            keep.append(line)
    return "\n".join(keep)


def _evaluate(node: ast.expr, namespace: dict):
    return eval(compile(ast.Expression(node), "tests.py", "eval"), namespace)


def run_code(source: str) -> str:
    """Run a program in a fresh session that the terminal then shares. Returns {ok, output, error, ms}."""
    global _session, _console
    _session = {"__name__": "__main__"}
    _console = _code.InteractiveConsole(_session, filename="<terminal>")
    out = io.StringIO()
    start = time.perf_counter()
    error = None
    with _captured(out):
        try:
            exec(compile(source, "solution.py", "exec"), _session)
        except SyntaxError as exc:
            error = "".join(traceback.format_exception_only(type(exc), exc)).strip()
        except BaseException:                       # noqa: BLE001 - report everything, including SystemExit
            error = _user_traceback("solution.py")
    return json.dumps({"ok": error is None, "output": _clip(out.getvalue()), "error": error,
                       "ms": round((time.perf_counter() - start) * 1000)})


def run_tests(source: str, tests: str) -> str:
    """Run the learner's code, then each test. Returns {results, passed, total, output, error, ms}."""
    namespace: dict = {"__name__": "__practice__"}
    out = io.StringIO()
    results = []
    error = None
    start = time.perf_counter()
    with _captured(out):
        try:
            exec(compile(source, "solution.py", "exec"), namespace)
        except SyntaxError as exc:
            error = "".join(traceback.format_exception_only(type(exc), exc)).strip()
        except BaseException:                       # noqa: BLE001
            error = _user_traceback("solution.py")
        if error is None:
            for node in ast.parse(tests).body:
                name = ast.get_source_segment(tests, node) or ""
                if not isinstance(node, ast.Assert):          # setup lines such as `root = TreeNode(2)`
                    try:
                        exec(compile(ast.Module([node], type_ignores=[]), "tests.py", "exec"), namespace)
                    except BaseException as exc:              # noqa: BLE001
                        results.append({"name": name, "passed": False, "error": f"{type(exc).__name__}: {exc}"})
                    continue
                result: dict = {"name": name[len("assert "):] if name.startswith("assert ") else name, "passed": False}
                test_start = time.perf_counter()
                try:
                    check = node.test
                    if isinstance(check, ast.Compare) and len(check.ops) == 1 and isinstance(check.ops[0], (ast.Eq, ast.Is)):
                        got = _evaluate(check.left, namespace)
                        expected = _evaluate(check.comparators[0], namespace)
                        result["passed"] = bool(got == expected) if isinstance(check.ops[0], ast.Eq) else got is expected
                        result["got"], result["expected"] = repr(got)[:500], repr(expected)[:500]
                    else:
                        result["passed"] = bool(_evaluate(check, namespace))
                except BaseException as exc:                  # noqa: BLE001
                    result["error"] = f"{type(exc).__name__}: {exc}"[:500]
                result["ms"] = round((time.perf_counter() - test_start) * 1000, 1)
                results.append(result)
    passed = sum(1 for result in results if result["passed"])
    return json.dumps({"results": results, "passed": passed, "total": len(results), "output": _clip(out.getvalue()),
                       "error": error, "ms": round((time.perf_counter() - start) * 1000)})


def console_push(line: str) -> str:
    """Feed one line to the terminal (a Python REPL sharing the last run's variables). Returns {more, output}."""
    out = io.StringIO()
    with _captured(out):
        try:
            more = _console.push(line)
        except SystemExit:
            more = False
            print("SystemExit ignored in the terminal")
    return json.dumps({"more": bool(more), "output": _clip(out.getvalue())})


def console_reset() -> str:
    _console.resetbuffer()
    return json.dumps({"more": False, "output": ""})
