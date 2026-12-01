# 003: Unit testing with unittest

**Area:** Testing · **Date:** 2026-12-01

A unit test is a small piece of code that calls one function (a "unit") with
known inputs and checks that the output is what you expect. Python ships with
`unittest` in the standard library, so you can write and run tests with no extra
installs. Good tests catch bugs early and let you refactor without fear.

## The idea in four steps

1. **Subclass `unittest.TestCase`.** Every method whose name starts with `test`
   becomes one test.
2. **Arrange, Act, Assert.** Set up inputs, call the function, then check the
   result with an assertion method such as `assertEqual`.
3. **Use fixtures for shared setup.** `setUp()` runs before every test method, so
   each test starts from a fresh, independent state (`tearDown()` cleans up after).
4. **Run them.** `python -m unittest` discovers files named `test*.py` by default
   and reports passes, failures (an assertion was false) and errors (an
   unexpected exception).

## Assertion methods you'll use most

| Method | Checks |
|---|---|
| `assertEqual(a, b)` | `a == b`, with a helpful diff when it fails |
| `assertTrue(x)` / `assertFalse(x)` | `bool(x)` is True / False |
| `assertIn(a, b)` | `a in b` |
| `assertAlmostEqual(a, b, places=2)` | floats are equal after rounding |
| `assertRaises(Err)` | the code inside the `with` block raises `Err` |
| `self.subTest(...)` | runs many cases in one test and reports each failure |

## What the example shows

`example.py` tests an `apply_discount(price, percent)` function: a typical case,
the edge cases (0% and 100%), rounding, and bad input that must raise
`ValueError`. It then runs the **same tests** against a buggy version that
subtracts the raw percent and skips validation. On the correct version all 7
tests pass; on the buggy one, 6 of 7 test methods fail. The one that still
passes is the 0% case, which shows why a single "happy path" test isn't enough:
edge cases and error cases are where bugs hide.

## Where you'll meet it

- **Every real codebase:** tests run in CI on each pull request before merging.
- **pytest:** the most popular third-party runner, and it can run `unittest`
  tests as-is.
- **Test-driven development (TDD):** write a failing test first, make it pass,
  then refactor.
- **Interviews:** "How would you test this function?" Name the normal case,
  edge cases (empty, zero, maximum) and invalid input.

## Interview one-liner

"A unit test calls one function with known inputs and asserts on the output. In
Python I'd subclass `unittest.TestCase`, use `setUp` for fresh fixtures, and
cover the normal path, the edge cases and the error cases, since a test suite
that only checks the happy path lets most bugs through."
