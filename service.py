"""Reusable ticket analysis service. Default mode is deterministic mock, not an LLM."""
from pathlib import Path
import json
import re
import pandas as pd
from schemas import TicketResult, ALLOWED_CATEGORIES
from baseline import keyword_predict, KEYWORDS

BASE = Path(__file__).resolve().parent

class ModelUnavailableError(RuntimeError):
    pass

def _clean_summary(ticket: str) -> str:
    """Produce a factual one-sentence summary from the supplied ticket text."""
    text = re.sub(r"\s+", " ", ticket).strip()
    # Keep a short extractive sentence; do not claim a fix/action occurred.
    words = text.split()
    clipped = " ".join(words[:24]).rstrip(" ,;:")
    if not clipped.endswith((".", "!", "?")):
        clipped += "."
    return clipped

def _v1_category(ticket: str) -> str:
    # v1 uses straightforward keyword evidence.
    return keyword_predict(ticket)

def _v2_category(ticket: str) -> str:
    # v2 adds explicit evidence weighting for high-risk/specific terms.
    text = ticket.lower()
    scores = {cat: 0 for cat in ALLOWED_CATEGORIES}
    for cat, terms in KEYWORDS.items():
        scores[cat] = sum(2 if len(term.split()) > 1 else 1 for term in terms if term in text)
    # Give security indicators priority when directly present.
    if any(x in text for x in ["phishing", "ransomware", "malware", "suspicious link", "fake invoice", "bank details"]):
        scores["Cybersecurity Concern"] += 3
    return max(ALLOWED_CATEGORIES, key=lambda c: scores[c])

def analyze_ticket(ticket: str, prompt_version: str = "v2", simulate_failure: bool = False) -> TicketResult:
    if not ticket or not ticket.strip():
        raise ValueError("Ticket text cannot be blank.")
    if simulate_failure:
        raise ModelUnavailableError("Simulated model backend failure. Please retry later.")
    if prompt_version not in ("v1", "v2"):
        raise ValueError("prompt_version must be v1 or v2.")
    category = _v1_category(ticket) if prompt_version == "v1" else _v2_category(ticket)
    if category not in ALLOWED_CATEGORIES:
        raise ValueError("Model returned a category outside the allowed category list.")
    summary = _clean_summary(ticket)
    return TicketResult(category=category, summary=summary, prompt_version=prompt_version, mode="mock")
