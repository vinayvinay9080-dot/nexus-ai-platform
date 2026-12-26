import hashlib, math, re
from collections import Counter

STOP = set("the a an and or to of in is are for on with as by at from this that it be".split())
def tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP and len(t) > 2]

def embed(text: str, dimensions: int = 384) -> list[float]:
    vector = [0.0] * dimensions
    counts = Counter(tokens(text))
    for token, count in counts.items():
        digest = hashlib.sha256(token.encode()).digest()
        index = int.from_bytes(digest[:4], "big") % dimensions
        sign = 1 if digest[4] % 2 == 0 else -1
        vector[index] += sign * (1 + math.log(count))
    norm = math.sqrt(sum(v*v for v in vector)) or 1
    return [round(v/norm, 6) for v in vector]

def cosine(a: list[float], b: list[float]) -> float:
    return sum(x*y for x, y in zip(a, b))

def chunk_text(text: str, size: int = 900, overlap: int = 140) -> list[str]:
    clean = re.sub(r"\s+", " ", text).strip()
    if len(clean) <= size: return [clean] if clean else []
    chunks, start = [], 0
    while start < len(clean):
        end = min(len(clean), start + size)
        if end < len(clean):
            boundary = clean.rfind(". ", start, end)
            if boundary > start + size // 2: end = boundary + 1
        chunks.append(clean[start:end].strip())
        if end >= len(clean): break
        start = max(end - overlap, start + 1)
    return chunks

def summarize(text: str, sentences: int = 4) -> str:
    parts = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 25]
    if not parts: return text[:600]
    freq = Counter(tokens(text))
    ranked = sorted(parts, key=lambda s: sum(freq[t] for t in tokens(s)) / max(len(tokens(s)), 1), reverse=True)
    selected = ranked[:sentences]
    return " ".join(sorted(selected, key=parts.index))
