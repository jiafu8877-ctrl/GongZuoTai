#!/usr/bin/env python3
"""Encrypt URLs into native-lib.cpp kGateUrl and/or kEntryUrl for one project only.

AES-128-GCM, blob = nonce12 || ciphertext || tag16.
Prefers pycryptodome; if missing, uses JAVA_HOME / Android Studio JBR / java_home.
Never pip-install in a retry loop.
"""
from __future__ import annotations

import argparse
import os
import re
import secrets
import subprocess
import sys
import tempfile

AES = None
try:
    from Cryptodome.Cipher import AES as _AES  # type: ignore

    AES = _AES
except ImportError:
    try:
        from Crypto.Cipher import AES as _AES  # type: ignore

        AES = _AES
    except ImportError:
        AES = None


def find_java_home() -> str | None:
    env = os.environ.get("JAVA_HOME")
    if env and os.path.isfile(os.path.join(env, "bin", "javac")):
        return env
    studio = "/Applications/Android Studio.app/Contents/jbr/Contents/Home"
    if os.path.isfile(os.path.join(studio, "bin", "javac")):
        return studio
    try:
        out = subprocess.check_output(
            ["/usr/libexec/java_home"], text=True, stderr=subprocess.DEVNULL
        ).strip()
        if out and os.path.isfile(os.path.join(out, "bin", "javac")):
            return out
    except (OSError, subprocess.CalledProcessError):
        pass
    return None


_JAVA_SRC = r"""
import javax.crypto.Cipher;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.SecretKeySpec;
import java.security.SecureRandom;
import java.nio.charset.StandardCharsets;

public class SealGcm {
    static byte[] hex(String s) {
        int n = s.length() / 2;
        byte[] out = new byte[n];
        for (int i = 0; i < n; i++) out[i] = (byte) Integer.parseInt(s.substring(i * 2, i * 2 + 2), 16);
        return out;
    }
    static String hexOut(byte[] b) {
        StringBuilder sb = new StringBuilder();
        for (byte x : b) sb.append(String.format("%02x", x & 0xff));
        return sb.toString();
    }
    public static void main(String[] args) throws Exception {
        byte[] key = hex(args[0]);
        String mode = args[1];
        if ("enc".equals(mode)) {
            byte[] nonce = new byte[12];
            new SecureRandom().nextBytes(nonce);
            Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
            c.init(Cipher.ENCRYPT_MODE, new SecretKeySpec(key, "AES"), new GCMParameterSpec(128, nonce));
            byte[] ct = c.doFinal(args[2].getBytes(StandardCharsets.UTF_8));
            byte[] out = new byte[12 + ct.length];
            System.arraycopy(nonce, 0, out, 0, 12);
            System.arraycopy(ct, 0, out, 12, ct.length);
            System.out.print(hexOut(out));
        } else {
            byte[] blob = hex(args[2]);
            Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
            c.init(Cipher.DECRYPT_MODE, new SecretKeySpec(key, "AES"), new GCMParameterSpec(128, blob, 0, 12));
            byte[] plain = c.doFinal(blob, 12, blob.length - 12);
            System.out.print(new String(plain, StandardCharsets.UTF_8));
        }
    }
}
"""


def _java_run(key: bytes, mode: str, payload: str) -> str:
    home = find_java_home()
    if not home:
        raise SystemExit(
            "Need AES-128-GCM: install pycryptodome, or set JAVA_HOME / Android Studio JBR. Do not pip-loop."
        )
    javac = os.path.join(home, "bin", "javac")
    java = os.path.join(home, "bin", "java")
    with tempfile.TemporaryDirectory(prefix="seal-gcm-") as tmp:
        src = os.path.join(tmp, "SealGcm.java")
        open(src, "w", encoding="utf-8").write(_JAVA_SRC)
        subprocess.check_call([javac, src], cwd=tmp)
        return subprocess.check_output(
            [java, "-cp", tmp, "SealGcm", key.hex(), mode, payload],
            cwd=tmp,
            text=True,
        )


def read_key(secret_cpp: str) -> bytes:
    text = open(secret_cpp, "r", encoding="utf-8").read()
    left = re.search(
        r"left(?:\[[^\]]*\])?\s*=\s*\{([^}]+)\}", text, re.S
    )
    right = re.search(
        r"right(?:\[[^\]]*\])?\s*=\s*\{([^}]+)\}", text, re.S
    )
    if not left or not right:
        raise SystemExit(f"Cannot parse left/right in {secret_cpp}")

    def parse_bytes(blob: str) -> list[int]:
        return [int(x, 0) for x in re.findall(r"0x[0-9a-fA-F]+|\d+", blob)]

    key = bytes(parse_bytes(left.group(1)) + parse_bytes(right.group(1)))
    if len(key) != 16:
        raise SystemExit(f"Key length {len(key)} != 16")
    return key


def encrypt(url: str, key: bytes) -> bytes:
    if AES is not None:
        nonce = secrets.token_bytes(12)
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        ct, tag = cipher.encrypt_and_digest(url.encode("utf-8"))
        return nonce + ct + tag
    return bytes.fromhex(_java_run(key, "enc", url))


def decrypt(blob: bytes, key: bytes) -> str:
    if AES is not None:
        nonce, ct, tag = blob[:12], blob[12:-16], blob[-16:]
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        return cipher.decrypt_and_verify(ct, tag).decode("utf-8")
    return _java_run(key, "dec", blob.hex())


def format_array(blob: bytes) -> str:
    lines = []
    for i in range(0, len(blob), 12):
        chunk = blob[i : i + 12]
        lines.append("    " + ", ".join(f"0x{b:02x}" for b in chunk) + ",")
    return "\n".join(lines)


def replace_array(native_cpp: str, symbol: str, array_body: str) -> None:
    text = open(native_cpp, "r", encoding="utf-8").read()
    pattern = re.compile(
        rf"(static const uint8_t {symbol}\[\]\s*=\s*\{{)(.*?)(\n\s*\}};)",
        re.S,
    )
    if not pattern.search(text):
        raise SystemExit(f"{symbol} not found in {native_cpp}")
    new_text = pattern.sub(rf"\1\n{array_body}\3", text, count=1)
    open(native_cpp, "w", encoding="utf-8").write(new_text)


def parse_existing(native_cpp: str, symbol: str) -> bytes:
    text = open(native_cpp, "r", encoding="utf-8").read()
    m = re.search(
        rf"static const uint8_t {symbol}\[\]\s*=\s*\{{(.*?)\n\s*\}};",
        text,
        re.S,
    )
    if not m:
        raise SystemExit(f"cannot parse existing {symbol}")
    return bytes(int(x, 0) for x in re.findall(r"0x[0-9a-fA-F]+|\d+", m.group(1)))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True, help="Project root")
    ap.add_argument("--url", help="Plain https URL for kEntryUrl (legacy)")
    ap.add_argument("--entry-url", help="Plain https URL for kEntryUrl")
    ap.add_argument("--gate-url", help="Plain https URL for kGateUrl")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    entry = args.entry_url or args.url
    gate = args.gate_url
    if not entry and not gate:
        raise SystemExit("need --entry-url and/or --gate-url")

    root = os.path.abspath(args.project)
    if not os.path.isdir(root):
        raise SystemExit(f"project not found: {root}")
    secret = os.path.join(root, "app/src/main/cpp/secret.cpp")
    native = os.path.join(root, "app/src/main/cpp/native-lib.cpp")
    for p in (secret, native):
        if not os.path.isfile(p):
            raise SystemExit(f"missing {p}")

    key = read_key(secret)

    def seal(symbol: str, url: str) -> None:
        try:
            old = decrypt(parse_existing(native, symbol), key)
            print(f"old {symbol}: {old}")
        except Exception as e:
            print(f"old {symbol}: (decrypt failed: {e})")
        blob = encrypt(url, key)
        check = decrypt(blob, key)
        if check != url:
            raise SystemExit(f"{symbol} round-trip mismatch")
        print(f"new {symbol}: {check}")
        print(f"bytes:   {len(blob)}")
        body = format_array(blob)
        if args.dry_run:
            print(body)
            return
        replace_array(native, symbol, body)
        print(f"updated {symbol} in {native}")

    if gate:
        seal("kGateUrl", gate)
    if entry:
        seal("kEntryUrl", entry)


if __name__ == "__main__":
    main()
