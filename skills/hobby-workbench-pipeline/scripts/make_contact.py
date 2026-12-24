#!/usr/bin/env python3
"""Random contact email + CN mobile for legal pages. New every run."""
from __future__ import annotations

import argparse
import json
import random
import string
import sys

DOMAINS = ("163.com", "126.com", "qq.com", "outlook.com")
BANNED_EMAIL = {"fotuyj250@163.com", "iris.blend@outlook.com"}
BANNED_PHONE = {"15601993579"}


def email() -> str:
    for _ in range(20):
        user = "".join(random.choices(string.ascii_lowercase, k=random.randint(6, 10)))
        user += "".join(random.choices(string.digits, k=random.randint(2, 4)))
        out = f"{user}@{random.choice(DOMAINS)}"
        if out not in BANNED_EMAIL:
            return out
    raise SystemExit("could not make email")


def phone() -> str:
    prefixes = (
        "130", "131", "132", "133", "135", "136", "137", "138", "139",
        "150", "151", "152", "153", "155", "156", "157", "158", "159",
        "180", "181", "182", "183", "185", "186", "187", "188", "189",
        "191", "193", "195", "198", "199",
    )
    for _ in range(20):
        out = random.choice(prefixes) + "".join(random.choices(string.digits, k=8))
        if out not in BANNED_PHONE:
            return out
    raise SystemExit("could not make phone")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    e, p = email(), phone()
    if args.json:
        sys.stdout.write(json.dumps({"email": e, "phone": p}, ensure_ascii=False) + "\n")
    else:
        sys.stdout.write(f"{e}\n{p}\n")


if __name__ == "__main__":
    main()
