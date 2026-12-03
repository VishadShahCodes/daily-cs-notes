# 005: Object storage vs block storage

**Area:** Cloud · **Date:** 2026-12-03

Cloud providers sell storage in two main shapes. **Block storage** looks like a
raw disk attached to one machine: the operating system splits it into numbered,
fixed-size blocks and builds a file system on top. **Object storage** is a huge
flat bucket of whole files ("objects"), each found by a key and reached over an
HTTP API from anywhere.

## The idea in three steps

1. **Block storage addresses blocks.** A disk is a row of blocks (often 4 KiB).
   A file system remembers which blocks hold each file, so changing one byte
   means rewriting just the block that contains it. Examples: AWS EBS, Azure
   Managed Disks, Google Persistent Disk.
2. **Object storage addresses objects.** You `PUT` a whole object under a key
   like `videos/2026/video.mp4`, along with metadata (content type, custom
   tags), and `GET` it back. Objects are not edited in place: to change one byte
   you upload a new version of the whole object. Reading a byte range is
   allowed. Examples: Amazon S3, Azure Blob Storage, Google Cloud Storage.
3. **Folders in object storage are an illusion.** The namespace is flat; a
   "folder" is just a shared key prefix that list operations filter on.

The example measures step 1 vs step 2: editing one byte in a 1 MB file rewrote
4,096 bytes on the block device and 1,000,000 bytes in the object store.

## Trade-offs

| | Block storage | Object storage |
|---|---|---|
| Unit | Fixed-size block | Whole object + metadata |
| Access | Mounted as a disk by an OS | HTTP API (PUT / GET / LIST) |
| Small in-place edits | Cheap (one block) | Rewrite the whole object |
| Shared by many clients | Usually one machine at a time | Yes, from anywhere |
| Scale | Sized up front per volume | Effectively unlimited, pay per GB |
| Good for | Databases, OS boot disks | Backups, media, logs, data lakes |

A third shape, **file storage** (NFS, AWS EFS, Azure Files), sits in between: a
shared file system that several machines mount at once.

## Where you'll meet it

- **Databases** run on block storage, because they constantly update small
  pages in place.
- **Data lakes** keep Parquet or CSV files in S3 or GCS, and engines such as
  Spark read them by prefix.
- **Static websites, user uploads and backups** usually live in object storage.
- **System design interviews:** "Design YouTube / Dropbox" expects video or file
  blobs in object storage and their metadata in a database.

## Interview one-liner

"Block storage is a raw disk of fixed-size blocks that one machine mounts, so
small in-place updates are cheap, which suits databases. Object storage is a
flat, HTTP-accessed key-to-blob store with metadata that scales almost without
limit but replaces whole objects, which suits media, backups and data lakes."
