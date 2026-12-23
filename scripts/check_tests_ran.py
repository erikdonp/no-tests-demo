"""Fail unless real tests ran, and no test sits where the test runner does not look.

Run from the repository root, after the test step, with the same Python and PYTHONPATH:
    python scripts/check_tests_ran.py tests
Python 3.12+ already makes `python -m unittest` exit 5 when nothing ran; this check also
works on older Pythons, also fails when every test is skipped, and catches test files that
the runner never looks at (wrong folder, wrong name, pytest style, a folder with no __init__.py).
"""
import ast
import subprocess
import sys
import unittest
from pathlib import Path

START = sys.argv[1] if len(sys.argv) > 1 else "tests"  # the same folder as `discover -s`
FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item


def skipped(test):
    method = getattr(test, test._testMethodName, None)
    return any(getattr(o, "__unittest_skip__", False) for o in (type(test), method))


def has_tests(tree):
    if any(isinstance(n, FUNCS) and n.name.startswith("test_") for n in tree.body):
        return True  # pytest-style function: unittest never runs it
    for cls in (n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)):
        bases = [getattr(b, "id", getattr(b, "attr", "")) for b in cls.bases]
        if (cls.name.startswith("Test") or any(b.endswith("TestCase") for b in bases)) and any(
            isinstance(n, FUNCS) and n.name.startswith("test") for n in cls.body
        ):
            return True
    return False


tests = list(flatten(unittest.TestLoader().discover(START)))
problems = []
if not tests:
    problems.append(f"the runner found no tests in {START}/")
elif all(skipped(t) for t in tests):
    problems.append(f"all {len(tests)} tests in {START}/ are skipped, so none ran")

loaded = set()  # every file the runner took a test, or a test's base class, from
for t in tests:
    for cls in type(t).__mro__:
        f = getattr(sys.modules.get(cls.__module__), "__file__", None)
        if f:
            loaded.add(Path(f).resolve())
loaded.add(Path(__file__).resolve())

# Every .py file git knows about (tracked, or new and not ignored), including hidden folders.
listing = subprocess.run(
    ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "*.py"],
    capture_output=True, text=True, check=True,
).stdout
for name in sorted(filter(None, listing.split("\0"))):
    path = Path(name)
    if not path.is_file() or path.resolve() in loaded:
        continue
    try:
        if has_tests(ast.parse(path.read_text(encoding="utf-8"))):
            problems.append(f"{name}: has tests, but the runner never ran it")
    except (SyntaxError, UnicodeDecodeError, ValueError) as err:
        problems.append(f"{name}: cannot read it ({type(err).__name__}), so cannot tell if it has tests")

print(f"{len(tests)} tests found by the runner in {START}/")
for p in problems:
    print("FAIL:", p)
sys.exit(1 if problems else 0)
