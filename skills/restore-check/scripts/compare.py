"""Compare two small, offline restore samples. Python 3.9+, Linux or macOS."""
import hashlib
import json
import os
import stat
import sys
import tempfile
import zipfile
from pathlib import Path

MAX_ENTRIES = 20000
MAX_BYTES = 2 * 1024**3


class Incomplete(Exception):
    pass


def stamp(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def inventory(root):
    files = {}
    directories = set()
    remaining = MAX_BYTES
    entries = 0
    folder_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW

    def visit(fd, prefix):
        nonlocal remaining, entries
        before = stamp(os.fstat(fd))
        with os.scandir(fd) as listing:
            for entry in listing:
                entries += 1
                if entries > MAX_ENTRIES or len(prefix) >= 64:
                    raise Incomplete("sample_limit")
                name = entry.name
                key = prefix + (name,)
                info = os.stat(name, dir_fd=fd, follow_symlinks=False)
                if info.st_dev != before[0]:
                    raise Incomplete("different_device")
                if stat.S_ISDIR(info.st_mode):
                    directories.add(key)
                    child = os.open(name, folder_flags, dir_fd=fd)
                    try:
                        if stamp(info) != stamp(os.fstat(child)):
                            raise Incomplete("changed_during_read")
                        visit(child, key)
                    finally:
                        os.close(child)
                elif stat.S_ISREG(info.st_mode):
                    if info.st_nlink != 1:
                        raise Incomplete("hard_link")
                    if info.st_size > remaining:
                        raise Incomplete("sample_limit")
                    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
                    raw = os.open(name, flags, dir_fd=fd)
                    with os.fdopen(raw, "rb") as stream:
                        if stamp(info) != stamp(os.fstat(raw)):
                            raise Incomplete("changed_during_read")
                        digest = hashlib.sha256()
                        size = 0
                        for block in iter(lambda: stream.read(1024 * 1024), b""):
                            remaining -= len(block)
                            if remaining < 0:
                                raise Incomplete("sample_limit")
                            digest.update(block)
                            size += len(block)
                        if size != info.st_size or stamp(info) != stamp(os.fstat(raw)):
                            raise Incomplete("changed_during_read")
                        files[key] = digest.digest()
                else:
                    raise Incomplete("link_or_special_file")
        if before != stamp(os.fstat(fd)):
            raise Incomplete("changed_during_read")

    fd = os.open(root, folder_flags)
    try:
        visit(fd, ())
    finally:
        os.close(fd)
    return files, directories


def compare(source, restored):
    roots = [Path(p).absolute() for p in (source, restored)]
    for path in roots:
        if '..' in path.parts or any(p.is_symlink() for p in (path, *path.parents)):
            raise Incomplete("use_physical_paths")
    a, b = roots
    if a == b or a in b.parents or b in a.parents or a.samefile(b) or a == Path.home() or b == Path.home():
        raise Incomplete("use_separate_samples")
    left, dirs = inventory(a)
    if not left:
        raise Incomplete("no_reference_files")
    right, other_dirs = inventory(b)
    shared = left.keys() & right.keys()
    changed = sum(left[k] != right[k] for k in shared)
    gaps = dict(changed=changed, missing=len(left.keys() - right.keys()),
                extra=len(right.keys() - left.keys()), missing_dirs=len(dirs - other_dirs),
                extra_dirs=len(other_dirs - dirs))
    return dict(status="different" if any(gaps.values()) else "match",
                matched=len(shared) - changed, **gaps)


def demo():
    # Only these two synthetic names and bytes enter the test ZIP.
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        src, dst = base / "reference", base / "restored"
        src.mkdir()
        dst.mkdir()
        archive = base / "example.zip"
        with zipfile.ZipFile(archive, "w") as out:
            for name, data in [("first", b"one"), ("second", b"two")]:
                (src / name).write_bytes(data)
                out.writestr(name, data)
        with zipfile.ZipFile(archive) as inp:
            for name in ("first", "second"):
                (dst / name).write_bytes(inp.read(name))
        initial = compare(src, dst)
        (dst / "second").write_bytes(b"six")
        modified = compare(src, dst)
        if initial["matched"] != 2 or modified["changed"] != 1:
            raise Incomplete("demo_failed")
        return {"status": "demo", "after_restore": initial, "same_size_edit": modified}


def main(args):
    try:
        if os.name != "posix" or sys.version_info < (3, 9):
            raise Incomplete("requires_posix_python39")
        if args == ["--demo"]:
            result = demo()
        elif len(args) != 2:
            raise Incomplete("expected_two_directories_or_demo")
        elif os.geteuid() == 0:
            raise Incomplete("use_unprivileged_account")
        else:
            result = compare(*args)
    except Incomplete as exc:
        result = {"status": "incomplete", "reason": str(exc)}
    except (OSError, ValueError, RecursionError, zipfile.BadZipFile):
        result = {"status": "incomplete", "reason": "read_failed"}
    print(json.dumps(result, sort_keys=True))
    return {"match": 0, "demo": 0, "different": 1, "incomplete": 2}[result["status"]]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
