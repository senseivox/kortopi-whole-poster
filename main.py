#!/usr/bin/env python3
"""Write the bounty entry text to /output/entry.txt.

Reads entry.txt next to this file, validates it as UTF-8 text of
1-1000 characters, and writes it atomically to /output/entry.txt.
"""

import os
import sys
import tempfile
from pathlib import Path

# ENTRY_OUTPUT only overrides the destination for local testing;
# the bounty gate uses the default /output/entry.txt.
OUTPUT_PATH = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.txt"))
SOURCE_PATH = Path(__file__).resolve().parent / "entry.txt"
MIN_CHARS = 1
MAX_CHARS = 1000


def main() -> int:
    try:
        raw = SOURCE_PATH.read_bytes()
    except OSError as exc:
        print(f"error: cannot read {SOURCE_PATH}: {exc}", file=sys.stderr)
        return 1

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        print(f"error: {SOURCE_PATH} is not valid UTF-8: {exc}", file=sys.stderr)
        return 1

    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        print(
            f"error: entry must be {MIN_CHARS}-{MAX_CHARS} characters, "
            f"got {len(text)}",
            file=sys.stderr,
        )
        return 1

    data = text.encode("utf-8")

    try:
        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(
            dir=str(OUTPUT_PATH.parent), prefix=".entry-", suffix=".tmp"
        )
        try:
            with os.fdopen(fd, "wb") as tmp_file:
                tmp_file.write(data)
                tmp_file.flush()
                os.fsync(tmp_file.fileno())
            os.replace(tmp_name, OUTPUT_PATH)
            # mkstemp creates the temp file mode 0600; the grader runs as
            # another user, so make the output world-readable.
            os.chmod(OUTPUT_PATH, 0o644)
        except BaseException:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise
    except OSError as exc:
        print(f"error: cannot write {OUTPUT_PATH}: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
