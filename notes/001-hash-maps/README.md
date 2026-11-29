# 001: How hash maps work

**Area:** Data structures · **Date:** 2026-11-29

A hash map stores key-value pairs and finds any key in **O(1) time on average**,
whatever its size. Python's `dict` and `set`, Java's `HashMap` and the hash index
in a database all work this way.

## The idea in three steps

1. **Hash the key.** A hash function turns the key into a large integer, such as
   `hash("apple")`. The same key always gives the same number.
2. **Pick a bucket.** Take that number modulo the table size (`h % capacity`) to
   choose a slot in an array.
3. **Store or look up there.** Reading or writing an array slot is a single step,
   so the cost doesn't grow with the number of items.

## Collisions

Two different keys can land in the same bucket. There are two common fixes:

- **Chaining:** each bucket holds a small list of `(key, value)` pairs, and a
  lookup scans just that short list. The example below uses this.
- **Open addressing:** on a collision, probe the next free slot. CPython's
  `dict` does this.

## Why it stays fast: resizing

As the table fills, buckets get crowded and lookups slow down. The fix is to
**resize**: once the *load factor* (`items / capacity`) passes a limit (0.75
here), double the array and re-insert everything. One resize costs O(n), but it
happens so rarely that each insert still costs O(1) *amortized*.

## Complexity

| Operation | Average | Worst case (every key collides) |
|---|---|---|
| Insert | O(1) amortized | O(n) |
| Lookup | O(1) | O(n) |
| Delete | O(1) | O(n) |

## Where you'll meet it

- **LeetCode:** "Two Sum", "Group Anagrams" and "Longest Consecutive Sequence"
  are all solved with a hash map.
- **Databases:** hash indexes, and hash joins in query engines.
- **Caches:** an LRU cache is a hash map plus a linked list.

## Interview one-liner

"A hash map hashes the key to an array index, so lookups are O(1) on average.
Collisions are handled by chaining or probing, and the table resizes when its
load factor gets too high, so inserts stay O(1) amortized."
