import re


def clean_text(text: str) -> str:
    """Normalize whitespace while preserving line breaks for section parsing."""
    if not text:
        return ""
    lines = [" ".join(line.split()) for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def tokenize(text: str) -> list[str]:
    """Extract lowercase alphanumeric/tech tokens from text."""
    if not text:
        return []
    return re.findall(r"[a-z0-9][a-z0-9+#.\-]*", text.lower())
