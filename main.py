#!/usr/bin/env python3
"""Write one line to $ENTRY_OUTPUT (default /output/entry.txt) and print it."""
import os
import pathlib

LINE = "Sorry I'm running 10 minutes late — I left on time, then spent 12 minutes proving my keys weren't in the coat I swore they were in."
MAX_LEN = 140


def main() -> None:
    if "\n" in LINE or "\r" in LINE:
        raise ValueError("entry must be a single line")
    if not LINE.strip():
        raise ValueError("entry must not be empty")
    if len(LINE) > MAX_LEN:
        raise ValueError(f"entry is {len(LINE)} characters; limit is {MAX_LEN}")
    out = pathlib.Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.txt"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(LINE + "\n", encoding="utf-8")
    os.chmod(out, 0o644)
    print(LINE)


if __name__ == "__main__":
    main()
