"""WasteMatch matching engine: weighted multi-criteria scoring.
score = 0.30*category + 0.20*text cosine + 0.20*quantity + 0.15*quality + 0.15*distance
"""
import math, re
from collections import Counter

CITIES = {  # name: (lat, lon)
    "Delhi": (28.61, 77.21), "Noida": (28.57, 77.32), "Greater Noida": (28.47, 77.50),
    "Gurugram": (28.46, 77.03), "Faridabad": (28.41, 77.31), "Ghaziabad": (28.67, 77.45),
    "Jaipur": (26.91, 75.79), "Ludhiana": (30.90, 75.86), "Mumbai": (19.08, 72.88),
    "Pune": (18.52, 73.86), "Ahmedabad": (23.02, 72.57), "Kanpur": (26.45, 80.35),
}
CATEGORIES = ["Metal", "Plastic", "Paper & Pulp", "Textile", "Chemical", "Organic", "Construction", "E-waste"]
GRADE = {"A": 3, "B": 2, "C": 1}

def haversine(c1, c2):
    (a, b), (c, d) = CITIES[c1], CITIES[c2]
    p = math.pi / 180
    h = math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))

def tokens(text):
    return Counter(re.findall(r"[a-z]{3,}", text.lower()))

def cosine(t1, t2):
    dot = sum(t1[w] * t2[w] for w in t1)
    n = math.sqrt(sum(v * v for v in t1.values())) * math.sqrt(sum(v * v for v in t2.values()))
    return dot / n if n else 0.0

def score(offer, need):
    """offer, need: dict-like rows. Returns (score 0-100, breakdown dict)."""
    cat = 1.0 if offer["category"] == need["category"] else 0.0
    txt = cosine(tokens(offer["material"] + " " + offer["description"]),
                 tokens(need["material"] + " " + need["description"]))
    qty = min(offer["quantity"], need["quantity"]) / max(offer["quantity"], need["quantity"])
    gap = GRADE[offer["quality"]] - GRADE[need["quality"]]
    qual = 1.0 if gap >= 0 else max(0.0, 1 + 0.5 * gap)
    dist = haversine(offer["city"], need["city"])
    near = max(0.0, 1 - dist / 500)
    total = 0.30 * cat + 0.20 * txt + 0.20 * qty + 0.15 * qual + 0.15 * near
    return round(total * 100, 1), {"Category": cat, "Text similarity": txt, "Quantity fit": qty,
                                    "Quality": qual, "Proximity": near, "km": round(dist)}

def find_matches(listing, others, top=5):
    out = []
    for o in others:
        offer, need = (listing, o) if listing["kind"] == "offer" else (o, listing)
        s, b = score(offer, need)
        if s >= 55:
            out.append({"listing": o, "score": s, "parts": b})
    return sorted(out, key=lambda x: -x["score"])[:top]
