"""Check answer sentences against explicit statements in a policy."""

import argparse
import json
import re
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal


LIST_MARKER = r"(?:[-*•]|\d+[.)])[ \t]+"
BLOCK_BREAK = re.compile(rf"\n(?:[ \t]*\n|(?=[ \t]*{LIST_MARKER}))")
# Keep dotted abbreviations such as U.S. and e.g. inside the statement.
SENTENCE_BREAK = re.compile(r"(?<=[.!?])(?<!\b[A-Za-z]\.[A-Za-z]\.)\s+")


@dataclass(frozen=True)
class Verdict:
    claim: str
    status: Literal["supported", "unsupported"]
    evidence: str | None


def statements(text: str) -> Iterator[str]:
    """Yield sentence-sized units from paragraphs and plain-text list items."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    for block in BLOCK_BREAK.split(text):
        block = re.sub(rf"^[ \t]*{LIST_MARKER}", "", block.strip())
        for sentence in SENTENCE_BREAK.split(block):
            if sentence := sentence.strip():
                yield sentence


def comparison_key(statement: str) -> str:
    return " ".join(statement.split()).removesuffix(".")


def check(reference: str, answer: str) -> list[Verdict]:
    """Return one verdict per answer unit in reading order."""
    reference_statements: dict[str, str] = {}
    for statement in statements(reference):
        reference_statements.setdefault(comparison_key(statement), statement)

    verdicts = []
    for claim in statements(answer):
        evidence = reference_statements.get(comparison_key(claim))
        status = "supported" if evidence is not None else "unsupported"
        verdicts.append(Verdict(claim, status, evidence))
    return verdicts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path, help="UTF-8 policy text file")
    parser.add_argument("answer", type=Path, help="UTF-8 answer text file")
    args = parser.parse_args()

    try:
        reference = args.reference.read_text(encoding="utf-8-sig")
        answer = args.answer.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        parser.error(str(error))

    rows = [asdict(verdict) for verdict in check(reference, answer)]
    print(json.dumps(rows, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
