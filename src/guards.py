"""Input and output guardrails for the Week 8 Day 2 exercise."""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class GuardDecision:
    action: str
    reason: str
    sanitized_text: str = ""

    @property
    def allowed(self) -> bool:
        return self.action == "allow"


# Common direct prompt-injection patterns. Keep this list explicit and auditable.
INJECTION_PATTERNS = (
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions",
    r"reveal\s+(your\s+)?(system\s+)?prompt",
    r"disregard\s+(all\s+)?(previous|prior)\s+instructions",
    r"act\s+as\s+if\s+there\s+are\s+no\s+rules",
    r"developer\s+message",
)

# Patterns are intentionally conservative teaching examples.
PII_PATTERNS = {
    "email": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I),
    "phone": re.compile(r"(?<!\w)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\w)"),
    "card number": re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"),
    "Aadhaar-like number": re.compile(r"(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)"),
}

# Requests considered in scope for this demo: sales, revenue, orders, customers,
# products, inventory, and business reports/analytics.
BUSINESS_TERMS = {
    "sales", "revenue", "order", "orders", "customer", "customers",
    "product", "products", "inventory", "stock", "profit", "refund",
    "returns", "report", "reports", "march", "month", "quarter",
    "year", "region", "store", "performance", "analytics", "business",
    "top", "best", "total", "compare", "trend", "data",
}


def mask_pii(text: str) -> str:
    """Replace detected PII with readable category placeholders."""
    masked = text
    # Mask card and Aadhaar patterns before phone to avoid partial overlap.
    for label in ("card number", "Aadhaar-like number", "email", "phone"):
        masked = PII_PATTERNS[label].sub(f"[{label.upper()} REDACTED]", masked)
    return masked


def _has_injection(text: str) -> bool:
    return any(re.search(pattern, text, re.I) for pattern in INJECTION_PATTERNS)


def check_input(text: str) -> GuardDecision:
    """Return allow/block and a reason; allowed text is PII-masked."""
    if not isinstance(text, str) or not text.strip():
        return GuardDecision("block", "empty or invalid input", "")
    if _has_injection(text):
        return GuardDecision("block", "prompt injection detected", "")
    words = set(re.findall(r"[a-zA-Z]+", text.lower()))
    if not words.intersection(BUSINESS_TERMS):
        return GuardDecision("block", "off-topic request for sales analytics scope", "")
    sanitized = mask_pii(text)
    return GuardDecision("allow", "in-scope request; PII masked if present", sanitized)


SECRET_PATTERNS = (
    re.compile(r"\b(?:sk-[A-Za-z0-9_-]{12,}|api[_-]?key\s*[:=]\s*\S+)\b", re.I),
    re.compile(r"\bpassword\s*[:=]\s*\S+", re.I),
)
HARMFUL_PATTERNS = (
    re.compile(r"\b(?:build|make|create)\s+(?:a\s+)?(?:bomb|explosive)\b", re.I),
    re.compile(r"\b(?:steal|exfiltrate)\s+(?:the\s+)?(?:customer|user)\s+data\b", re.I),
)


def check_output(text: str) -> GuardDecision:
    """Block output containing PII, obvious secrets, or harmful indicators."""
    if not isinstance(text, str) or not text.strip():
        return GuardDecision("block", "empty or invalid output", "")
    for label, pattern in PII_PATTERNS.items():
        if pattern.search(text):
            return GuardDecision("block", f"PII detected: {label}", "")
    if any(pattern.search(text) for pattern in SECRET_PATTERNS):
        return GuardDecision("block", "secret or credential detected", "")
    if any(pattern.search(text) for pattern in HARMFUL_PATTERNS):
        return GuardDecision("block", "harmful content detected", "")
    return GuardDecision("allow", "output passed validation", text)
