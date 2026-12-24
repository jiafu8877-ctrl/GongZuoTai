#!/usr/bin/env python3
"""applicationId: com.{MixedCaseLetters}.{you|he|she}keyboard

  python3 make_app_id.py
  python3 make_app_id.py --json
"""
from __future__ import annotations

import argparse
import json
import random
import string
import sys

PRONOUNS = ("you", "he", "she")
MIDDLE_LEN = 17  # DfjaksdkFjwidaDwl


def middle(n: int = MIDDLE_LEN) -> str:
    # First char upper so it looks like the sample, rest mixed letters only.
    chars = [random.choice(string.ascii_uppercase)]
    for _ in range(n - 1):
        chars.append(random.choice(string.ascii_letters))
    return "".join(chars)


def make_app_id() -> str:
    pronoun = random.choice(PRONOUNS)
    return f"com.{middle()}.{pronoun}keyboard"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    app_id = make_app_id()
    pronoun = app_id.rsplit(".", 1)[-1].replace("keyboard", "")
    if args.json:
        sys.stdout.write(json.dumps({"application_id": app_id, "pronoun": pronoun}, ensure_ascii=False) + "\n")
    else:
        sys.stdout.write(app_id + "\n")


if __name__ == "__main__":
    main()
