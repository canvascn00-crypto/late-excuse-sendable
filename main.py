#!/usr/bin/env python3
"""Write one line to $ENTRY_OUTPUT (default /output/entry.txt) and print it.

The entry is a single sendable excuse for being late. It is validated
before anything is written, so a bad edit fails loudly instead of
producing a non-compliant submission file.
"""
import os
import pathlib
import unicodedata

LINE = "Sorry I'm running 10 minutes late — I left on time, then spent 12 minutes proving my keys weren't in the coat I swore they were in."
MAX_LEN = 140
DEFAULT_OUTPUT = "/output/entry.txt"


def validate_entry(line: str, max_len: int = MAX_LEN) -> str:
    """Return ``line`` unchanged if it is a compliant single-line entry.

    Raises ValueError with a specific reason otherwise. Checks, in
    order: type, emptiness, surrounding whitespace (which would make
    the character count ambiguous), embedded line breaks / tabs /
    other control characters, and the character limit.
    """
    if not isinstance(line, str):
        raise ValueError("entry must be a string")
    if not line.strip():
        raise ValueError("entry must not be empty")
    if line != line.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    for char in line:
        if char in "\n\r\t":
            raise ValueError("entry must be a single line without tabs")
        if unicodedata.category(char) == "Cc":
            raise ValueError(f"entry contains a control character: {char!r}")
    if len(line) > max_len:
        raise ValueError(f"entry is {len(line)} characters; limit is {max_len}")
    # Copy checks: it has to read as one finished, sendable sentence,
    # not a draft fragment. No double spaces, no placeholder or
    # markup leftovers, no link/mention a boss would have to parse,
    # and it must end with terminal punctuation.
    if "  " in line:
        raise ValueError("entry must not contain double spaces")
    lowered = line.lower()
    for marker in ("todo", "tbd", "lorem", "http://", "https://", "www.", "@"):
        if marker in lowered:
            raise ValueError(f"entry must be sendable as-is; found {marker!r}")
    if any(char in line for char in "[]{}<>"):
        raise ValueError("entry must not contain placeholder brackets")
    if line[-1] not in ".!?":
        raise ValueError("entry must end with terminal punctuation")
    if "late" not in lowered:
        raise ValueError("entry must actually say the sender is late")
    return line


def output_path() -> pathlib.Path:
    """Resolve the destination from $ENTRY_OUTPUT, falling back to default."""
    return pathlib.Path(os.environ.get("ENTRY_OUTPUT") or DEFAULT_OUTPUT)


def write_entry(line: str, out: pathlib.Path) -> None:
    """Write ``line`` plus a trailing newline to ``out`` atomically.

    The content goes to a temporary file in the same directory first
    and is then moved over the destination with os.replace(), so an
    interrupted run can never leave a truncated entry behind. The
    temporary file is cleaned up if anything fails before the move.
    """
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    try:
        tmp.write_text(line + "\n", encoding="utf-8")
        os.chmod(tmp, 0o644)
        os.replace(tmp, out)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def main() -> None:
    line = validate_entry(LINE)
    write_entry(line, output_path())
    print(line)


if __name__ == "__main__":
    main()
