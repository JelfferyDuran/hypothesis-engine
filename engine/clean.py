"""Strip web/HTML/citation boilerplate so NLP sees prose, not markup or affiliations."""
import re

_MD_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_URL = re.compile(r"https?://\S+")
_EMAIL = re.compile(r"\S+@\S+\.\S+")

# lines that are never content (nav / cookie banners / citation metadata / affiliations)
_DROP_LINE = [
    re.compile(p, re.I) for p in [
        r"^\s*#",
        r"cookies",
        r"quick search by citation",
        r"^\s*go!\s*$",
        r"^\s*got it",
        r"learn more",
        r"^\s*skip to",
        r"^\s*(prev|next)\b",
        r"author information",
        r"contributed equally",
        r"^\s*(received|accepted|published|revised|reviewed)\b",
        r"correspondence",
        r"conflict of interest",
        r"^\s*(funding|acknowledg|supplementary|abbreviations)\b",
        r"open access",
        r"creative commons",
        r"^\s*citation:",
        r"^\s*editor\b",
        r"^\s*(share|twitter|facebook|linkedin|reddit|email)\b",
        r"^\s*\d+\.\s+\S+.*doi:",
        r"^\s*pmid\b",
        r"^\s*doi:",
        r"^\s*(division|department|school|institute|center|centre|university|college|faculty|laboratory|lab\b|chair)",
        r"^\s*\(\d+\)",
        r"^\s*(figure|fig\.|table)\s*\d",
        r"^\s*reprinted|^\s*copyright|^\s*all rights reserved",
        r"^\s*abstract\s*$",
        # web-extract chrome & truncation footers (never corpus content)
        r"^\s*\[\.\.\. middle omitted",
        r"^\s*[─\-]{3,}\s*\[?TRUNCATED",
        r"^\s*showing\s+[\d,]+\s*chars",
        r"^\s*full text saved to",
        r"^\s*to read the omitted middle",
        r"^\s*skip to main content",
        r"^\s*dot gov\b",
        r"^\s*https\s*$",
        r"means it'?s official",
        r"federal government websites",
        r"^\s*return to top",
        r"^\s*a2a\s*$",
        r"^\s*error code:",
        r"^\s*pmcid\b",
        r"^\s*pmc\b",
        r"^\s*journal\b",
        r"^\s*cfr title",
        r"^\s*pub\.\s*l\.",
        r"^\s*for definitions",
        r"^\s*authorities\s*\(cfr\)",
        r"^\s*set out",
        r"^\s*\|\s*\d+",
        r"^\s*\|?\s*part\s+\d+",
    ]
]
# superscript author/affiliation markers e.g. "Ross CA(1), Poirier MA."
_AUTHOR_MARK = re.compile(r"\(\d+\)")
_BARE_AUTHORS = re.compile(r"^[A-Z][\w\-]+ [A-Z]{1,4}([,.]|$)")
_ADDRESS = re.compile(r"\b(Room|Building|Avenue|Ave|Street|Road|Boulevard|Blvd|Suite|"
                      r"Floor|Drive|Lane|Highway|Campus|P\.?O\.? Box|Zip)\b", re.I)
_GEO = re.compile(r"\b(usa|u\.s\.a|united states|china|japan|germany|france|italy|spain|"
                  r"canada|brazil|india|korea|taiwan|singapore|australia|israel|belgium|"
                  r"netherlands|sweden|switzerland|austria|denmark|norway|ireland|poland|"
                  r"russia|mexico|argentina|chile|portugal|finland|greece|turkey|egypt|iran|"
                  r"thailand|malaysia|indonesia|south africa|new zealand|uk|united kingdom)\b", re.I)
_ZIP = re.compile(r"\b\d{5}(?:-\d{4})?\b")
_POSTAL = re.compile(r"\b\d{4,6}\b")
_AFFIL_STRONG = re.compile(r"\b(university|universidad|college|faculty|school of|institute|"
                           r"institutes|department of|hospital|key laboratory|laborator(?:y|ies)|"
                           r"health sciences|medical school|academy of)\b", re.I)


def _is_boiler(line):
    if any(p.search(line) for p in _DROP_LINE):
        return True
    if _AUTHOR_MARK.search(line) and len(line) < 200:
        return True
    if "@" in line:
        return True
    if _ADDRESS.search(line):
        return True
    if _ZIP.search(line):
        return True
    # short line naming a country is an affiliation, not content
    if _GEO.search(line) and len(line) < 180:
        return True
    if _POSTAL.search(line) and len(line) < 140 and line.count(",") >= 1:
        return True
    if _AFFIL_STRONG.search(line):
        return True
    # short line that is just "Surname AB, Surname CD." author list
    if len(line) < 90 and _BARE_AUTHORS.match(line):
        return True
    return False


def _unwrap(lines):
    """Join hard-wrapped lines back into paragraphs (a blank line = paragraph break)."""
    paras, cur = [], []
    for ln in lines:
        if not ln.strip():
            if cur:
                paras.append(" ".join(cur))
                cur = []
        else:
            cur.append(ln.strip())
    if cur:
        paras.append(" ".join(cur))
    return "\n\n".join(paras)


def clean_text(text):
    text = _MD_LINK.sub(r"\1", text)          # keep link label, drop url+params
    text = _EMAIL.sub(" ", text)
    text = _URL.sub(" ", text)
    text = text.replace("\u00a7", " section ").replace("|", " ")
    # drop the web-extract truncation footer (chrome, never corpus content)
    cut = text.find("[TRUNCATED]")
    if cut == -1:
        cut = text.find("Full text saved to:")
    if cut != -1:
        text = text[:cut]
    kept = [ln.rstrip() for ln in text.splitlines()]
    kept = [ln for ln in kept if not ln.strip() or not _is_boiler(ln)]
    out = _unwrap(kept)
    out = re.sub(r"\*\*|\*|`|>|#+", " ", out)   # markdown emphasis / headers
    out = re.sub(r"[ \t]{2,}", " ", out)
    return out.strip()
