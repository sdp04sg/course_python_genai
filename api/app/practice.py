"""Turn a problem's reference solution into an in-browser practice exercise.

A reference solution is a Python script: imports, constants and the definitions to write, followed by
tests (top-level asserts plus any setup lines). `derive_practice` keeps everything up to the last
definition as starter code, with the bodies of the functions and classes you must write replaced by
`pass`, and uses everything after it as the tests. Small helper types such as `TreeNode` stay as given.
"""

import ast
from pathlib import Path

# Helpers that a problem gives you rather than asks you to write.
GIVEN_CLASSES = {"Node", "ListNode", "TreeNode", "_Node"}
GIVEN_FUNCTIONS = {"from_list", "to_list", "build_list", "build_tree"}
DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)

RUNNER_SOURCE = (Path(__file__).with_name("practice_runner.py")).read_text(encoding="utf-8")


def _start_line(node: ast.stmt) -> int:
    decorators = getattr(node, "decorator_list", [])
    return min([decorator.lineno for decorator in decorators] + [node.lineno])


def _header(node: ast.FunctionDef | ast.ClassDef, lines: list[str]) -> list[str]:
    """The decorator, def/class and signature lines, without comments that might give the answer away."""
    first_body_line = node.body[0].lineno
    header = lines[_start_line(node) - 1 : first_body_line - 1]
    return [line for index, line in enumerate(header) if index == 0 or not line.strip().startswith("#")]


def _docstring_lines(node: ast.FunctionDef | ast.ClassDef, lines: list[str]) -> list[str]:
    first = node.body[0]
    if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
        return lines[first.lineno - 1 : first.end_lineno]
    return []


def _stub_function(node: ast.FunctionDef, lines: list[str]) -> str:
    indent = " " * node.body[0].col_offset
    body = _docstring_lines(node, lines) + [f"{indent}# Write your solution here.", f"{indent}pass"]
    return "\n".join(_header(node, lines) + body)


def _stub_class(node: ast.ClassDef, lines: list[str]) -> str:
    parts = ["\n".join(_header(node, lines) + _docstring_lines(node, lines))]
    for item in node.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            parts.append(_stub_function(item, lines))
        elif not (isinstance(item, ast.Expr) and isinstance(item.value, ast.Constant)):
            parts.append("\n".join(lines[_start_line(item) - 1 : item.end_lineno]))   # class attributes
    return "\n\n".join(parts)


def derive_practice(solution: str) -> dict:
    """Return {"starter": code, "tests": code, "functions": names to write} for a reference solution."""
    tree = ast.parse(solution)
    lines = solution.splitlines()
    last_definition = max((index for index, node in enumerate(tree.body) if isinstance(node, DEFINITIONS)), default=-1)
    if last_definition < 0 or last_definition == len(tree.body) - 1:
        raise ValueError("a practice solution needs definitions followed by tests")
    given, tests = tree.body[: last_definition + 1], tree.body[last_definition + 1 :]

    blocks: list[str] = []
    functions: list[str] = []
    for node in given:
        source = "\n".join(lines[_start_line(node) - 1 : node.end_lineno])
        if isinstance(node, DEFINITIONS) and node.name not in GIVEN_CLASSES | GIVEN_FUNCTIONS:
            functions.append(node.name)
            blocks.append(_stub_class(node, lines) if isinstance(node, ast.ClassDef) else _stub_function(node, lines))
        else:
            blocks.append(source)

    def kind(node: ast.stmt) -> str:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            return "import"
        return "assign" if isinstance(node, (ast.Assign, ast.AnnAssign)) else "definition"

    starter = ""
    for index, block in enumerate(blocks):
        if index:
            previous, now = kind(given[index - 1]), kind(given[index])
            starter += "\n" if previous == now != "definition" else "\n\n" if previous == "import" and now == "assign" else "\n\n\n"
        starter += block
    if not functions:
        raise ValueError("a practice solution must define at least one function or class to write")
    return {
        "starter": starter + "\n",
        "tests": "\n".join(lines[_start_line(tests[0]) - 1 :]).strip("\n") + "\n",
        "functions": functions,
    }
