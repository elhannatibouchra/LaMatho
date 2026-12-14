"""The cloud demo has four independent, revocable credentials."""
import argparse
from base64 import b64decode
from binascii import Error
from hashlib import sha256
from hmac import compare_digest
import json
import re
from secrets import token_urlsafe

MEMBER = re.compile(r"[a-z][a-z0-9_-]{1,31}")
TOKEN = re.compile(r"[A-Za-z0-9_-]{43}")
DIGEST = re.compile(r"[a-f0-9]{64}")
CHALLENGE = 'Basic realm="LaMatho demo", charset="UTF-8"'
API_LIMIT = 300


def digest(value):
    return sha256(value.encode()).hexdigest()


def load_access(raw):
    try:
        access = json.loads(raw)
        if (not isinstance(access, dict) or len(access) != 4
                or not all(MEMBER.fullmatch(name) and isinstance(key, str) and DIGEST.fullmatch(key)
                           for name, key in access.items())
                or len(set(access.values())) != 4):
            raise ValueError
    except (TypeError, ValueError):
        raise RuntimeError("LAMATHO_TEAM_ACCESS must contain four distinct member IDs and SHA-256 digests") from None
    return access


def authenticate(header, access):
    scheme, _, value = header.partition(" ")
    if scheme.lower() != "basic" or not value or len(value) > 128:
        return None
    try:
        name, separator, token = b64decode(value, validate=True).decode("ascii").partition(":")
    except (Error, ValueError):
        return None
    if not separator or not MEMBER.fullmatch(name) or not TOKEN.fullmatch(token):
        return None
    expected = access.get(name)
    valid = compare_digest(digest(token), expected or "0" * 64)
    return name if expected and valid else None


def session_digest(token, member, access):
    return digest(f"{member}:{access[member]}:{token}" if member else token)


def main():
    parser = argparse.ArgumentParser(description="Generate four demo credentials on a private terminal.")
    parser.add_argument("members", nargs=4)
    members = parser.parse_args().members
    if len(set(members)) != 4 or not all(MEMBER.fullmatch(name) for name in members):
        parser.error("Specify four distinct, lowercase member IDs.")
    tokens = {name: token_urlsafe(32) for name in members}
    print("One-time credentials. Distribute each one privately.")
    for name, token in tokens.items():
        print(f"{name}  {token}")
    print("\nValue for LAMATHO_TEAM_ACCESS")
    print(json.dumps({name: digest(token) for name, token in tokens.items()}, separators=(",", ":")))


if __name__ == "__main__":
    main()
