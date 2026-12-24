#!/usr/bin/env python3
"""Create a release keystore under <project>/app/ with keytool.

Alias and both passwords equal the signing name.
CN=阿伟, O=company, L=address (commas stripped), C=CN.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys


def name_stem(raw: str) -> str:
    base = os.path.basename(raw.strip())
    if base.endswith(".keystore"):
        base = base[: -len(".keystore")]
    if not base:
        raise SystemExit("empty signing name")
    return base


def dname(company: str, address: str) -> str:
    def clean(s: str) -> str:
        return " ".join(s.replace(",", " ").replace('"', "").split())

    return f"CN=阿伟, O={clean(company)}, L={clean(address)}, C=CN"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--name", required=True, help="Signing file name; alias and passwords match")
    ap.add_argument("--company", required=True)
    ap.add_argument("--address", required=True)
    args = ap.parse_args()

    stem = name_stem(args.name)
    root = os.path.abspath(args.project)
    app = os.path.join(root, "app")
    os.makedirs(app, exist_ok=True)
    keystore = os.path.join(app, f"{stem}.keystore")
    if os.path.exists(keystore):
        raise SystemExit(f"already exists: {keystore}")

    cmd = [
        "keytool",
        "-genkey",
        "-v",
        "-keystore",
        keystore,
        "-alias",
        stem,
        "-keyalg",
        "RSA",
        "-keysize",
        "2048",
        "-validity",
        "10000",
        "-storepass",
        stem,
        "-keypass",
        stem,
        "-dname",
        dname(args.company, args.address),
    ]
    print(" ".join(cmd))
    subprocess.check_call(cmd)

    props = os.path.join(root, "keystore.properties")
    open(props, "w", encoding="utf-8").write(
        "\n".join(
            [
                f"storeFile=app/{stem}.keystore",
                f"storePassword={stem}",
                f"keyAlias={stem}",
                f"keyPassword={stem}",
                "",
            ]
        )
    )
    print(f"wrote {keystore}")
    print(f"wrote {props}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        sys.exit(e.returncode)
