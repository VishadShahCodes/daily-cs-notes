"""A hash map with separate chaining and automatic resizing.

Run: python notes/001-hash-maps/example.py
"""


class HashMap:
    def __init__(self, capacity: int = 8, max_load: float = 0.75) -> None:
        self._buckets: list[list[tuple]] = [[] for _ in range(capacity)]
        self._size = 0
        self._max_load = max_load
        self.resizes = 0

    def _bucket(self, key) -> list[tuple]:
        return self._buckets[hash(key) % len(self._buckets)]

    def put(self, key, value) -> None:
        bucket = self._bucket(key)
        for i, (k, _) in enumerate(bucket):
            if k == key:  # key exists: overwrite
                bucket[i] = (key, value)
                return
        bucket.append((key, value))
        self._size += 1
        if self._size / len(self._buckets) > self._max_load:
            self._resize()

    def get(self, key, default=None):
        for k, v in self._bucket(key):
            if k == key:
                return v
        return default

    def delete(self, key) -> bool:
        bucket = self._bucket(key)
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                self._size -= 1
                return True
        return False

    def _resize(self) -> None:
        old = self._buckets
        self._buckets = [[] for _ in range(len(old) * 2)]
        for bucket in old:
            for k, v in bucket:
                self._bucket(k).append((k, v))
        self.resizes += 1

    def __len__(self) -> int:
        return self._size

    def longest_chain(self) -> int:
        return max(len(b) for b in self._buckets)


if __name__ == "__main__":
    m = HashMap()
    for i in range(1000):
        m.put(f"student-{i}", i * 2)

    assert len(m) == 1000
    assert m.get("student-42") == 84
    assert m.get("missing") is None

    m.put("student-42", -1)  # overwrite keeps the size the same
    assert m.get("student-42") == -1 and len(m) == 1000

    assert m.delete("student-42") and not m.delete("student-42")
    assert len(m) == 999

    # Resizing keeps chains short, which is what keeps lookups O(1).
    print(f"items: {len(m)}, resizes: {m.resizes}, longest chain: {m.longest_chain()}")
    assert m.longest_chain() <= 8

    # The same idea solves LeetCode #1, Two Sum, in one pass.
    def two_sum(nums: list[int], target: int) -> tuple[int, int]:
        seen: dict[int, int] = {}  # value -> index
        for i, n in enumerate(nums):
            if target - n in seen:
                return seen[target - n], i
            seen[n] = i
        raise ValueError("no solution")

    assert two_sum([2, 7, 11, 15], 9) == (0, 1)
    print("all checks passed")
