"""Educational baselines: transparent keyword scoring and TF-IDF cosine similarity."""
import json
from pathlib import Path
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE = Path(__file__).resolve().parent
CATEGORIES = [x["name"] for x in json.loads((BASE / "categories.json").read_text(encoding="utf-8"))]

KEYWORDS = {
    "Account Access": ["password", "login", "sign in", "locked", "authentication", "mfa", "verification code", "credentials", "account disabled"],
    "Wi-Fi and Network": ["wifi", "wi-fi", "wireless", "network", "vpn", "ethernet", "internet", "ip address", "connection timeout"],
    "Email and Calendar": ["email", "mailbox", "outlook", "calendar", "inbox", "outbox", "synchronize", "mail"],
    "Learning Platform": ["lms", "learning platform", "course page", "quiz", "assignment", "lecture recording", "gradebook", "discussion forum"],
    "Software Installation": ["install", "installer", "software", "licence", "license", "activate", "update", "application", "ide"],
    "Hardware and Devices": ["keyboard", "monitor", "laptop", "desktop", "mouse", "battery", "docking station", "webcam", "fan", "headset"],
    "Student Portal": ["student portal", "timetable", "enrolment", "enrollment", "registration", "student record", "fee statement", "modules", "examination schedule"],
    "Printing Services": ["print", "printer", "printing", "queue", "quota", "release station", "paper jam", "printed"],
    "Cybersecurity Concern": ["phishing", "suspicious", "ransomware", "malware", "fake", "unknown link", "unfamiliar link", "antivirus", "unauthorized", "bank details"],
    "Classroom Technology": ["projector", "classroom", "lecture room", "podium", "microphone", "speakers", "hdmi", "interactive screen", "document camera", "lecture capture"],
}

def keyword_predict(ticket: str) -> str:
    text = ticket.lower()
    scores = {cat: sum(1 for term in terms if term in text) for cat, terms in KEYWORDS.items()}
    # stable tie-break order
    return max(CATEGORIES, key=lambda c: scores[c])

def tfidf_predict(ticket: str, reference_df: pd.DataFrame) -> str:
    """Find nearest development/reference ticket using TF-IDF vectors and cosine similarity."""
    train = reference_df[reference_df["split"] == "development"]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
    matrix = vectorizer.fit_transform(train["ticket"].tolist() + [ticket])
    similarities = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
    best_index = similarities.argmax()
    return str(train.iloc[best_index]["expected_category"])
