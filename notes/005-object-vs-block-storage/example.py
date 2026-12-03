"""Block storage vs object storage, simulated in memory.

A block device is a row of fixed-size, numbered blocks that you can rewrite
one at a time. An object store is a flat map of key -> (bytes, metadata) where
you put and get whole objects. Editing one byte shows the difference.

Run: python notes/005-object-vs-block-storage/example.py
"""

import hashlib

BLOCK_SIZE = 4096


class BlockDevice:
    """A disk: numbered fixed-size blocks, read and written one block at a time."""

    def __init__(self, num_blocks: int) -> None:
        self._data = bytearray(num_blocks * BLOCK_SIZE)
        self.bytes_written = 0

    def write_block(self, n: int, block: bytes) -> None:
        assert len(block) == BLOCK_SIZE, "blocks are always full-sized"
        self._data[n * BLOCK_SIZE:(n + 1) * BLOCK_SIZE] = block
        self.bytes_written += BLOCK_SIZE

    def read_block(self, n: int) -> bytes:
        return bytes(self._data[n * BLOCK_SIZE:(n + 1) * BLOCK_SIZE])


class TinyFileSystem:
    """A file system maps a file name to the list of blocks that hold it."""

    def __init__(self, disk: BlockDevice) -> None:
        self.disk = disk
        self.files: dict[str, tuple[list[int], int]] = {}  # name -> (blocks, size)
        self._next_free = 0

    def write_file(self, name: str, data: bytes) -> None:
        blocks = []
        for start in range(0, len(data), BLOCK_SIZE):
            chunk = data[start:start + BLOCK_SIZE].ljust(BLOCK_SIZE, b"\0")
            self.disk.write_block(self._next_free, chunk)
            blocks.append(self._next_free)
            self._next_free += 1
        self.files[name] = (blocks, len(data))

    def read_file(self, name: str) -> bytes:
        blocks, size = self.files[name]
        return b"".join(self.disk.read_block(b) for b in blocks)[:size]

    def patch_byte(self, name: str, offset: int, value: int) -> None:
        """Change one byte in place: read, modify and rewrite just one block."""
        blocks, _ = self.files[name]
        n = blocks[offset // BLOCK_SIZE]
        block = bytearray(self.disk.read_block(n))
        block[offset % BLOCK_SIZE] = value
        self.disk.write_block(n, bytes(block))


class ObjectStore:
    """A bucket: flat key -> (bytes, metadata). Objects are replaced, never patched."""

    def __init__(self) -> None:
        self._objects: dict[str, tuple[bytes, dict]] = {}
        self.bytes_written = 0

    def put(self, key: str, data: bytes, **metadata) -> str:
        checksum = hashlib.md5(data).hexdigest()
        self._objects[key] = (bytes(data), {**metadata, "checksum": checksum})
        self.bytes_written += len(data)
        return checksum

    def get(self, key: str) -> bytes:
        return self._objects[key][0]

    def get_range(self, key: str, start: int, end: int) -> bytes:
        return self._objects[key][0][start:end]  # reading part of an object is fine

    def head(self, key: str) -> dict:
        return dict(self._objects[key][1])

    def list(self, prefix: str = "") -> list[str]:
        # There are no real folders: "photos/2026/" is just the start of a key.
        return sorted(k for k in self._objects if k.startswith(prefix))


if __name__ == "__main__":
    video = bytes(i % 251 for i in range(1_000_000))  # a ~1 MB "file"

    # --- Block storage: edit one byte, rewrite one block ---------------------
    disk = BlockDevice(num_blocks=300)
    fs = TinyFileSystem(disk)
    fs.write_file("video.mp4", video)
    after_upload = disk.bytes_written
    fs.patch_byte("video.mp4", offset=500_000, value=7)
    block_cost = disk.bytes_written - after_upload

    assert fs.read_file("video.mp4")[500_000] == 7
    assert block_cost == BLOCK_SIZE
    print(f"block storage: 1-byte edit rewrote {block_cost:,} bytes (one block)")

    # --- Object storage: edit one byte, re-upload the whole object -----------
    bucket = ObjectStore()
    first = bucket.put("videos/2026/video.mp4", video, content_type="video/mp4")
    after_upload = bucket.bytes_written
    edited = bytearray(bucket.get("videos/2026/video.mp4"))
    edited[500_000] = 7
    second = bucket.put("videos/2026/video.mp4", bytes(edited), content_type="video/mp4")
    object_cost = bucket.bytes_written - after_upload

    assert object_cost == len(video)
    assert first != second  # new content, new checksum
    assert bucket.get_range("videos/2026/video.mp4", 500_000, 500_001) == b"\x07"
    print(f"object storage: 1-byte edit rewrote {object_cost:,} bytes (whole object)")

    # Metadata travels with the object, and "folders" are only key prefixes.
    bucket.put("videos/2025/old.mp4", b"x", content_type="video/mp4")
    bucket.put("logs/app.log", b"started\n", content_type="text/plain")
    assert bucket.head("logs/app.log")["content_type"] == "text/plain"
    assert bucket.list("videos/") == ["videos/2025/old.mp4", "videos/2026/video.mp4"]
    assert bucket.list("videos/2026/") == ["videos/2026/video.mp4"]

    print(f"object store rewrote {object_cost // block_cost}x more bytes for the same edit")
    print("all checks passed")
