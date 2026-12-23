import re
from typing import Literal, Optional, TypedDict


class ParsedVoiceEntry(TypedDict):
    name: str
    amount: float
    type: Literal["credit", "payment"]


# Map Urdu and Arabic-Indic digits to standard ASCII digits before extracting numbers.
_DIGIT_TRANSLATION = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")

CREDIT_KEYWORDS = ("de diya", "udhaar", "udhar", "diya", "credit", "ادھار", "دیا")
PAYMENT_KEYWORDS = ("wapas", "mila", "liye", "jama", "payment", "ada", "paid", "واپس")

# Common Urdu/English filler words that often sit between a name and the amount/keyword.
_FILLER_WORDS = {
    "ko", "ne", "se", "ka", "ki", "ke", "ne", "rs", "rs.", "pkr", "rupees", "rupay",
    "کو", "نے", "سے", "کا", "کی", "کے", "روپے",
}


def _detect_type(lowered_text: str) -> Optional[Literal["credit", "payment"]]:
    has_credit = any(kw in lowered_text for kw in CREDIT_KEYWORDS)
    has_payment = any(kw in lowered_text for kw in PAYMENT_KEYWORDS)

    if has_credit and not has_payment:
        return "credit"
    if has_payment and not has_credit:
        return "payment"
    # If both or neither appear, the intent is ambiguous.
    return None


def _extract_amount(normalized_text: str) -> tuple[Optional[float], Optional[re.Match]]:
    # Allow comma-separated thousands like 1,500 or decimals like 250.50.
    match = re.search(r"\b\d[\d,]*(?:\.\d+)?\b", normalized_text)
    if not match:
        return None, None
    raw_number = match.group(0).replace(",", "")
    try:
        amount = float(raw_number)
    except ValueError:
        return None, None
    if amount <= 0:
        return None, None
    return amount, match


def _extract_name(normalized_text: str, amount_match: re.Match) -> str:
    lowered = normalized_text.lower()

    # Cut the text at the earliest boundary (amount or first transaction keyword).
    cut_index = amount_match.start()
    for kw in CREDIT_KEYWORDS + PAYMENT_KEYWORDS:
        idx = lowered.find(kw)
        if idx != -1 and idx < cut_index:
            cut_index = idx

    prefix = normalized_text[:cut_index].strip()
    words = [w for w in prefix.split() if w.lower() not in _FILLER_WORDS]
    name = " ".join(words).strip()

    # Title-case ASCII names for consistency while leaving Urdu script untouched.
    if name and name.isascii():
        name = name.title()
    return name


def parse_voice_entry(text: str) -> Optional[ParsedVoiceEntry]:
    """Parse a spoken Urdu/English ledger sentence into name, amount, and type.

    Returns None when the sentence is missing a valid amount, clear intent, or name.
    """
    if not text or not text.strip():
        return None

    normalized = text.strip().translate(_DIGIT_TRANSLATION)
    entry_type = _detect_type(normalized.lower())
    if entry_type is None:
        return None

    amount, amount_match = _extract_amount(normalized)
    if amount is None or amount_match is None:
        return None

    name = _extract_name(normalized, amount_match)
    if not name:
        return None

    return {"name": name, "amount": amount, "type": entry_type}
