# 004: SQL joins explained with sqlite3

**Area:** Databases · **Date:** 2026-12-02

A join combines rows from two tables by matching a condition, usually a foreign
key equal to a primary key. The join *type* decides what happens to rows that
find no match: drop them, or keep them with `NULL`s. The example uses Python's
built-in `sqlite3`, so it runs anywhere without a database server.

## The idea in three steps

1. **Pair up rows.** For each row on the left, find every row on the right where
   the `ON` condition is true (`e.student_id = s.id`).
2. **Emit one output row per pair.** A left row with two matches appears twice
   (Asha is enrolled in two courses, so she shows up twice).
3. **Decide about the leftovers.** Rows with no match are dropped or kept,
   padded with `NULL`, depending on the join type.

## The join types

| Join | Keeps | Rows in the example |
|---|---|---|
| `INNER JOIN` | Only matching pairs | 4 |
| `LEFT JOIN` | All left rows, `NULL` where no match | 5 (adds Dara, no courses) |
| `RIGHT JOIN` | All right rows | mirror of LEFT |
| `FULL OUTER JOIN` | All rows from both sides | 6 (adds the orphan "Stats" row) |
| Self join | A table joined to itself | student → mentor |

SQLite only gained `RIGHT` and `FULL OUTER JOIN` in version 3.39.0, so the
example builds FULL OUTER from a `LEFT JOIN` plus a `UNION ALL` of the unmatched
right rows. That works on every version.

## Two patterns worth knowing

- **Anti-join:** `LEFT JOIN ... WHERE right.key IS NULL` finds rows with *no*
  match, such as students not enrolled in anything.
- **The WHERE trap:** putting a condition on the right table in `WHERE`
  (`WHERE e.course = 'SQL'`) throws away the `NULL` rows, so your LEFT JOIN
  quietly behaves like an INNER JOIN. Put that condition in the `ON` clause
  instead if you want to keep every left row. The example shows both: 2 rows
  versus 4.

## Where you'll meet it

- **Analytics and reporting:** almost every query joins a fact table (orders,
  events) to dimension tables (customers, products).
- **Data pipelines:** LEFT JOIN + `IS NULL` is the standard way to find missing
  or orphaned records during data-quality checks.
- **LeetCode SQL:** "Combine Two Tables" (LEFT JOIN), "Customers Who Never Order"
  (anti-join) and "Employees Earning More Than Their Managers" (self join).
- **Interviews:** "What's the difference between INNER and LEFT JOIN?" is one of
  the most common SQL screening questions.

## Interview one-liner

"A join pairs rows from two tables that satisfy the ON condition. INNER keeps
only the matches, LEFT keeps every left row and fills NULLs where nothing
matched, and FULL OUTER keeps unmatched rows from both sides. Watch out for
filters on the right table in WHERE, which turn a LEFT JOIN into an INNER one."
