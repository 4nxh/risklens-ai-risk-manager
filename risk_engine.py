"""Explainable payment-risk scoring on fully synthetic data.

The engine is deliberately rule based. Every point in a score can be traced
back to one named signal, so a reviewer can see why a case was approved,
sent for review, or rejected. No real merchant, customer, or transaction
data is used anywhere in this project.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field


APPROVE_BELOW = 35
REJECT_AT = 70


@dataclass
class Signal:
    name: str
    points: int
    detail: str


@dataclass
class ScoredCase:
    case_id: str
    merchant: str
    amount_inr: int
    score: int
    decision: str
    label: str  # synthetic ground truth: "fraud" or "genuine"
    signals: list[Signal] = field(default_factory=list)


# Each rule: (feature key, test, points, signal name, plain-English detail)
RULES = [
    ("doc_mismatch", lambda v: v is True, 22,
     "Document mismatch",
     "Onboarding document details do not match the application."),
    ("doc_quality_low", lambda v: v is True, 8,
     "Poor document quality",
     "Uploaded document image is blurry or partly unreadable."),
    ("account_age_days", lambda v: v < 7, 12,
     "Very new account",
     "Merchant account is less than a week old."),
    ("account_age_days", lambda v: 7 <= v < 30, 6,
     "New account",
     "Merchant account is less than a month old."),
    ("velocity_1h", lambda v: v >= 25, 18,
     "High transaction velocity",
     "25 or more transactions in the last hour."),
    ("velocity_1h", lambda v: 12 <= v < 25, 9,
     "Raised transaction velocity",
     "12 to 24 transactions in the last hour."),
    ("amount_ratio", lambda v: v >= 8, 16,
     "Amount far above normal",
     "Amount is at least 8 times this merchant's usual ticket size."),
    ("amount_ratio", lambda v: 4 <= v < 8, 8,
     "Amount above normal",
     "Amount is 4 to 8 times this merchant's usual ticket size."),
    ("chargebacks_90d", lambda v: v >= 3, 20,
     "Repeated chargebacks",
     "3 or more chargebacks in the last 90 days."),
    ("chargebacks_90d", lambda v: v in (1, 2), 9,
     "Past chargeback",
     "1 or 2 chargebacks in the last 90 days."),
    ("device_shared", lambda v: v >= 4, 14,
     "Shared device",
     "Same device seen on 4 or more merchant accounts."),
    ("device_shared", lambda v: v in (2, 3), 6,
     "Device seen before",
     "Same device seen on 2 or 3 merchant accounts."),
    ("geo_mismatch", lambda v: v is True, 10,
     "Location mismatch",
     "Transaction location does not match the registered business location."),
    ("night_burst", lambda v: v is True, 6,
     "Unusual hour activity",
     "Burst of transactions between 1 AM and 5 AM."),
    ("refund_rate", lambda v: v >= 0.25, 12,
     "High refund rate",
     "25 percent or more of recent orders were refunded."),
    ("refund_rate", lambda v: 0.12 <= v < 0.25, 5,
     "Raised refund rate",
     "12 to 25 percent of recent orders were refunded."),
]

# Signals that lower risk. Points are negative.
TRUST_RULES = [
    ("account_age_days", lambda v: v >= 365, -10,
     "Established account",
     "Merchant account is more than a year old."),
    ("chargebacks_90d", lambda v: v == 0, -4,
     "Clean chargeback history",
     "No chargebacks in the last 90 days."),
    ("doc_verified", lambda v: v is True, -8,
     "Documents verified",
     "Onboarding documents passed verification checks."),
]


def score_case(features: dict) -> tuple[int, str, list[Signal]]:
    """Return (score 0-100, decision, fired signals) for one case."""
    signals: list[Signal] = []
    total = 0
    for key, test, points, name, detail in RULES + TRUST_RULES:
        if key in features and test(features[key]):
            signals.append(Signal(name=name, points=points, detail=detail))
            total += points
    score = max(0, min(100, total))
    if score < APPROVE_BELOW:
        decision = "approve"
    elif score < REJECT_AT:
        decision = "review"
    else:
        decision = "reject"
    signals.sort(key=lambda s: -abs(s.points))
    return score, decision, signals


MERCHANT_NAMES = [
    "Northwind Traders", "BlueKart Retail", "Sunrise Foods", "PixelPlay Games",
    "UrbanNest Living", "QuickMed Pharmacy", "TravelNest Holidays",
    "FitFuel Store", "CraftCorner", "MetroElectronics", "GreenLeaf Organics",
    "StyleHub Fashion", "BookBarn", "AutoParts Direct", "HomeGlow Decor",
    "EduSpark Courses", "PetCare Plus", "FreshBasket", "SoundWave Audio",
    "ToyTown India",
]


def _features(rng: random.Random, fraud: bool) -> dict:
    """Draw synthetic features. Fraud cases draw from riskier ranges."""
    # The two groups overlap on purpose. Real fraud often looks ordinary,
    # and genuine merchants sometimes trip risk signals during a sale,
    # a festival rush, or a document upload mistake.
    if fraud:
        return {
            "doc_mismatch": rng.random() < 0.38,
            "doc_quality_low": rng.random() < 0.32,
            "doc_verified": rng.random() < 0.45,
            "account_age_days": rng.choice([2, 5, 12, 30, 75, 180, 420, 700]),
            "velocity_1h": rng.randint(2, 38),
            "amount_ratio": round(rng.uniform(0.7, 11), 1),
            "chargebacks_90d": rng.choice([0, 0, 1, 1, 2, 3, 5]),
            "device_shared": rng.choice([1, 1, 2, 3, 4, 6]),
            "geo_mismatch": rng.random() < 0.36,
            "night_burst": rng.random() < 0.32,
            "refund_rate": round(rng.uniform(0.01, 0.38), 2),
        }
    return {
        "doc_mismatch": rng.random() < 0.09,
        "doc_quality_low": rng.random() < 0.2,
        "doc_verified": rng.random() < 0.72,
        "account_age_days": rng.choice([4, 15, 40, 90, 180, 365, 540, 720]),
        "velocity_1h": rng.randint(1, 26),
        "amount_ratio": round(rng.uniform(0.5, 6.5), 1),
        "chargebacks_90d": rng.choice([0, 0, 0, 1, 1, 2]),
        "device_shared": rng.choice([1, 1, 1, 2, 2, 3]),
        "geo_mismatch": rng.random() < 0.14,
        "night_burst": rng.random() < 0.16,
        "refund_rate": round(rng.uniform(0.0, 0.24), 2),
    }


def generate_cases(count: int = 600, seed: int = 42,
                   fraud_rate: float = 0.18) -> list[ScoredCase]:
    """Generate labelled synthetic cases and score each one."""
    rng = random.Random(seed)
    cases: list[ScoredCase] = []
    for i in range(count):
        fraud = rng.random() < fraud_rate
        features = _features(rng, fraud)
        score, decision, signals = score_case(features)
        cases.append(ScoredCase(
            case_id=f"SYN-{1000 + i}",
            merchant=rng.choice(MERCHANT_NAMES),
            amount_inr=rng.choice([499, 999, 1499, 2499, 4999, 9999, 24999, 49999]),
            score=score,
            decision=decision,
            label="fraud" if fraud else "genuine",
            signals=signals,
        ))
    return cases


def evaluate(cases: list[ScoredCase]) -> dict:
    """Confusion matrix and metrics.

    A case counts as flagged when it is routed to review or reject.
    Precision answers: of everything flagged, how much was truly fraud?
    Recall answers: of all true fraud, how much did we flag?
    """
    tp = sum(1 for c in cases if c.label == "fraud" and c.decision != "approve")
    fp = sum(1 for c in cases if c.label == "genuine" and c.decision != "approve")
    fn = sum(1 for c in cases if c.label == "fraud" and c.decision == "approve")
    tn = sum(1 for c in cases if c.label == "genuine" and c.decision == "approve")
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = (2 * precision * recall / (precision + recall)
          if precision + recall else 0.0)
    accuracy = (tp + tn) / len(cases) if cases else 0.0
    decisions = {d: sum(1 for c in cases if c.decision == d)
                 for d in ("approve", "review", "reject")}
    return {
        "total": len(cases),
        "fraud": tp + fn,
        "genuine": tn + fp,
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "precision": round(precision, 3),
        "recall": round(recall, 3),
        "f1": round(f1, 3),
        "accuracy": round(accuracy, 3),
        "decisions": decisions,
        "approve_below": APPROVE_BELOW,
        "reject_at": REJECT_AT,
    }
