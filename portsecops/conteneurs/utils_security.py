import re

SQLI_SIMPLE = [
    r"\b(select|union|insert|update|delete|drop|alter|create|shutdown)\b",
    r"--",
    r";\s*--",
    r"\bor\b\s+1=1",
    r"\/\*.*\*\/",
]

COMPILED = [re.compile(pat, re.IGNORECASE) for pat in SQLI_SIMPLE]


def contains_sqli(value: str) -> bool:
    if not isinstance(value, str):
        return False
    for rx in COMPILED:
        if rx.search(value):
            return True
    return False


def sanitize_str(value: str) -> str:
    # Basic sanitation: trim and replace control chars
    if not isinstance(value, str):
        return value
    v = value.strip()
    v = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", v)
    return v
