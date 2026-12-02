import re

OPEN_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")
CLOSE_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})\s*")
INLINE_CODE = re.compile(r"(`+)(.+?)\1")
LINK = re.compile(r"\]\(\s*<?([^)\s>]+)")
HEADING = re.compile(r" {0,3}#{1,6}[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$")
INLINE_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
CITATION = re.compile(r"\b(?:DEC|ICE|SDD|EVAL)-\d{4}\b")


def blank_fenced(text: str) -> list[str]:
    """Lines of text with fenced code blanked, keeping line numbers."""
    lines = []
    fence = None
    for line in text.split("\n"):
        if fence is None:
            opening = OPEN_FENCE.match(line)
            if opening:
                fence = opening.group(1)
                line = ""
        else:
            closing = CLOSE_FENCE.fullmatch(line)
            if closing and closing.group(1)[0] == fence[0] and len(closing.group(1)) >= len(fence):
                fence = None
            line = ""
        lines.append(line)
    return lines


def iter_links(text: str):
    for number, line in enumerate(blank_fenced(text), start=1):
        line = INLINE_CODE.sub(lambda m: " " * len(m.group(0)), line)
        for match in LINK.finditer(line):
            yield number, match.group(1)


def slugify(heading: str) -> str:
    """Approximation of GitHub's heading anchors."""
    text = INLINE_LINK.sub(r"\1", heading).lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def anchors(text: str) -> set[str]:
    seen: dict[str, int] = {}
    result = set()
    for line in blank_fenced(text):
        match = HEADING.match(line)
        if not match:
            continue
        slug = slugify(match.group(1))
        count = seen.get(slug, 0)
        result.add(slug if count == 0 else f"{slug}-{count}")
        seen[slug] = count + 1
    return result


def citations(lines: list[str]) -> dict[str, int]:
    """Document IDs cited in already blanked lines, with the first line of each."""
    found: dict[str, int] = {}
    for number, line in enumerate(lines, start=1):
        for match in CITATION.finditer(line):
            found.setdefault(match.group(0), number)
    return found
