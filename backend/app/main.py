import re

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="TamilCyber Sentinel API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# (reason, points, patterns)
SIGNALS = [
    ("Asks for secret details", 35, [r"\botp\b", r"\bpin\b", r"\bcvv\b", r"\bpassword\b", "ஓடிபி", "கடவுச்சொல்"]),
    ("Creates fear or hurry", 25, [r"\burgent", r"\bimmediately\b", r"\bblocked\b", r"\bsuspended\b", r"\barrest", "உடனே", "முடக்க"]),
    ("Offers money or a prize", 45, [r"\blottery\b", r"\bprize\b", r"\bwon\b", r"\bcashback\b", r"work from home", "பரிசு", "லாட்டரி"]),
    ("Pretends to be a bank or official", 20, [r"\bbank\b", r"\bkyc\b", r"\bpolice\b", r"\bcustoms\b", r"\baadhaa?r\b", "வங்கி", "காவல்"]),
    ("Pushes you to act", 15, [r"\bclick\b", r"\bverify\b", r"\bshare\b", r"\bpay\b", r"\binstall\b", "கிளிக்", "பகிர"]),
    ("Contains a link", 25, [r"(?:https?://|www\.|bit\.ly/)\S+"]),
]


class Message(BaseModel):
    text: str


@app.get("/")
def read_root():
    return {"message": "Welcome to TamilCyber Sentinel API"}


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "service": "TamilCyber Sentinel API"}


@app.post("/api/analyze")
def analyze(message: Message):
    text = message.text.lower()
    score, reasons, matched = 0, [], []

    for reason, points, patterns in SIGNALS:
        found = [m.group() for p in patterns if (m := re.search(p, text))]
        if found:
            score += points
            reasons.append(reason)
            matched += found

        # Lookalike link check: Greek or Russian letters inside a link
    for link in re.findall(r"(?:https?://|www\.)\S+", text):
        if re.search(r"[\u0370-\u03ff\u0400-\u04ff]", link):
            score += 50
            reasons.append("Link uses fake lookalike letters")
            matched.append(link)
            break
    score = min(score, 100)

    if score >= 60:
        risk = "high"
        advice = "Do not reply or click. Report at cybercrime.gov.in or call 1930."
    elif score >= 30:
        risk = "medium"
        advice = "Be careful. Check with the official source first."
    else:
        risk = "low"
        advice = "No common scam signs found. This does not prove it is safe."

    from pathlib import Path
    import joblib
    model = joblib.load(Path(__file__).parents[1] / "model.joblib")
    ai_label = model.predict([message.text])[0]
    reasons.append("AI model (practice version) says: " + ai_label)
    return {
        "risk": risk,
        "score": score,
        "reasons": reasons,
        "advice": advice,
        "matched_words": matched,
    }