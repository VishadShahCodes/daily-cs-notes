"""SQL joins (INNER, LEFT, emulated FULL OUTER, self join) using sqlite3.

Run: python notes/004-sql-joins/example.py
"""

import sqlite3


def setup() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.executescript(
        """
        CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT, mentor_id INTEGER);
        CREATE TABLE enrollments (student_id INTEGER, course TEXT);

        INSERT INTO students VALUES
            (1, 'Asha', NULL),
            (2, 'Ben', 1),
            (3, 'Chen', 1),
            (4, 'Dara', 2);          -- Dara has no enrollments

        INSERT INTO enrollments VALUES
            (1, 'SQL'),
            (1, 'Python'),           -- Asha matches twice
            (2, 'SQL'),
            (3, 'Cloud'),
            (99, 'Stats');           -- orphan: no student 99
        """
    )
    return db


def rows(db: sqlite3.Connection, sql: str) -> list[tuple]:
    return sorted(db.execute(sql).fetchall(), key=repr)


if __name__ == "__main__":
    db = setup()

    # INNER JOIN: only rows that match on both sides.
    inner = rows(db, """
        SELECT s.name, e.course
        FROM students s
        JOIN enrollments e ON e.student_id = s.id
    """)
    print("INNER:", inner)
    assert len(inner) == 4                      # Dara and the orphan are dropped
    assert ("Asha", "SQL") in inner and ("Asha", "Python") in inner

    # LEFT JOIN: every student; NULL (None) where nothing matches.
    left = rows(db, """
        SELECT s.name, e.course
        FROM students s
        LEFT JOIN enrollments e ON e.student_id = s.id
    """)
    print("LEFT: ", left)
    assert ("Dara", None) in left and len(left) == 5

    # Anti-join: students with no enrollments (LEFT JOIN + IS NULL).
    unenrolled = rows(db, """
        SELECT s.name
        FROM students s
        LEFT JOIN enrollments e ON e.student_id = s.id
        WHERE e.student_id IS NULL
    """)
    assert unenrolled == [("Dara",)]

    # FULL OUTER JOIN, emulated so it works on any SQLite version:
    # LEFT JOIN, plus the right-side rows that had no match.
    full = rows(db, """
        SELECT s.name, e.course
        FROM students s
        LEFT JOIN enrollments e ON e.student_id = s.id
        UNION ALL
        SELECT NULL, e.course
        FROM enrollments e
        LEFT JOIN students s ON s.id = e.student_id
        WHERE s.id IS NULL
    """)
    print("FULL: ", full)
    assert (None, "Stats") in full and ("Dara", None) in full and len(full) == 6

    # Self join: a table joined to itself (student -> mentor).
    mentors = rows(db, """
        SELECT s.name, m.name
        FROM students s
        JOIN students m ON m.id = s.mentor_id
    """)
    print("MENTORS:", mentors)
    assert mentors == [("Ben", "Asha"), ("Chen", "Asha"), ("Dara", "Ben")]

    # Trap: a filter on the right table in WHERE turns a LEFT JOIN into an INNER one.
    where_filter = rows(db, """
        SELECT s.name, e.course
        FROM students s
        LEFT JOIN enrollments e ON e.student_id = s.id
        WHERE e.course = 'SQL'
    """)
    on_filter = rows(db, """
        SELECT s.name, e.course
        FROM students s
        LEFT JOIN enrollments e ON e.student_id = s.id AND e.course = 'SQL'
    """)
    assert len(where_filter) == 2               # unmatched students vanish
    assert len(on_filter) == 4                  # every student kept
    assert ("Chen", None) in on_filter

    print("all checks passed")
