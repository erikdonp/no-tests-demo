# no-tests-demo

Test repository. It shows a required check, `test`, that fails when a test fails, when no test ran, and when a test file sits where the test runner does not look.

- `.github/workflows/tests.yml` has one job, `test`. It is the required check on `main`.
- `scripts/check_tests_ran.py` is the extra step. It fails when the runner found no tests, when every test is skipped, and when a file with tests is outside what the runner ran.
- `src/shouter/` is a tiny package. `tests/` holds its `unittest` tests.

Run it by hand:

```
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python scripts/check_tests_ran.py tests
```

All content here is made up.
