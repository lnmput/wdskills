"""List learned words or append new worksheet words, one per line."""
import argparse
import fcntl
import json
import sys
from pathlib import Path

MEMORY = Path(__file__).resolve().parents[1] / "历史单词.txt"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["list", "record"])
    args = parser.parse_args()
    if args.action == "list":
        print(MEMORY.read_text(encoding="utf-8-sig"), end="")
        return

    words = json.load(sys.stdin)
    if not isinstance(words, list) or not all(
        isinstance(word, str) and word.strip() and len(word.strip().splitlines()) == 1
        for word in words
    ):
        parser.error("请输入单词字符串组成的 JSON 数组")
    with MEMORY.open("a+", encoding="utf-8", newline="") as history:
        fcntl.flock(history, fcntl.LOCK_EX)
        history.seek(0)
        original = history.read()
        seen = {line.strip().casefold() for line in original.lstrip("\ufeff").splitlines()}
        additions = []
        for entry in words:
            word = entry.strip()
            if word.casefold() not in seen:
                seen.add(word.casefold())
                additions.append(word)
        if additions:
            newline = "\r\n" if "\r\n" in original else "\n"
            prefix = newline if original and not original.endswith(("\n", "\r")) else ""
            history.write(prefix + newline.join(additions) + newline)


if __name__ == "__main__":
    main()
