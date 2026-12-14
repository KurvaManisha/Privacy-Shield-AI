
import re
import ipaddress
from datetime import datetime


# ============================================================
# PRIVACY SHIELD AI - MULTI CATEGORY PII DETECTOR
# ============================================================

PATTERNS = {

    "EMAIL": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),

    "PHONE": re.compile(
        r"""
        (?<!\d)
        (?:\+91[\s-]?)?
        (?:
            [6-9]\d{9}
            |
            [6-9]\d{4}[\s-]\d{5}
            |
            [6-9]\d{2}[\s-]\d{3}[\s-]\d{4}
            |
            \([6-9]\d{2}\)[\s-]?\d{3}[\s-]?\d{4}
            |
            \([6-9]\d{4}\)[\s-]?\d{5}
        )
        (?!\d)
        """,
        re.VERBOSE
    ),

    "PAN": re.compile(
        r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
        re.IGNORECASE
    ),

    "AADHAAR": re.compile(
        r"(?<!\d)(?:\d{4}[\s-]?){2}\d{4}(?!\d)"
    ),

    "UPI_ID": re.compile(
        r"\b[a-zA-Z0-9._-]{2,}@[a-zA-Z][a-zA-Z0-9.-]*\b"
    ),

    "IFSC": re.compile(
        r"\b[A-Z]{4}0[A-Z0-9]{6}\b",
        re.IGNORECASE
    ),

    "PASSPORT": re.compile(
        r"\b[A-Z][0-9]{7}\b",
        re.IGNORECASE
    ),

    "GSTIN": re.compile(
        r"\b[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]\b",
        re.IGNORECASE
    ),

    "IP_ADDRESS": re.compile(
        r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
    ),

    "DATE_OF_BIRTH": re.compile(
        r"\b(?:DOB|Date of Birth|Birth Date)\s*[:=-]?\s*"
        r"(\d{2}[-/]\d{2}[-/]\d{4})\b",
        re.IGNORECASE
    ),
}


# ============================================================
# UNCERTAIN PHONE MATCH PATTERN
# ============================================================

REVIEW_NUMBER_PATTERN = re.compile(
    r"(?<!\w)(?:\+?\d[\d\s().-]{6,}\d)(?!\w)"
)

PHONE_CONTEXT_PATTERN = re.compile(
    r"\b(?:phone|mobile|contact|telephone|tel|alternate\s+number)\b",
    re.IGNORECASE
)


# ============================================================
# VALIDATION HELPERS
# ============================================================

def valid_ip(value):

    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


def valid_dob(match):

    try:
        date_value = match.group(1)

        for fmt in ("%d-%m-%Y", "%d/%m/%Y"):
            try:
                parsed = datetime.strptime(date_value, fmt)
                return parsed.date() <= datetime.today().date()
            except ValueError:
                continue

        return False

    except (ValueError, AttributeError):
        return False


def valid_aadhaar_format(value):

    digits = re.sub(r"\D", "", value)

    # Format validation only.
    # Does not verify Aadhaar authenticity or checksum.
    return len(digits) == 12 and digits[0] != "0"


# ============================================================
# MAIN PII DETECTION FUNCTION
# ============================================================

def detect_pii(text):

    if not isinstance(text, str):
        raise TypeError("Input must be text.")

    findings = []

    for pii_type, pattern in PATTERNS.items():

        for match in pattern.finditer(text):

            value = match.group(0)

            if pii_type == "IP_ADDRESS":
                if not valid_ip(value):
                    continue

            if pii_type == "AADHAAR":
                if not valid_aadhaar_format(value):
                    continue

            if pii_type == "DATE_OF_BIRTH":
                if not valid_dob(match):
                    continue

            findings.append({
                "type": pii_type,
                "value": value,
                "start": match.start(),
                "end": match.end()
            })

    findings.sort(
        key=lambda item: (item["start"], item["end"])
    )

    final_findings = []

    for finding in findings:

        if (
            final_findings
            and finding["start"] < final_findings[-1]["end"]
        ):
            continue

        final_findings.append(finding)

    return final_findings


# ============================================================
# UNCERTAIN MATCH DETECTION
# ============================================================

def detect_review_candidates(text):

    if not isinstance(text, str):
        raise TypeError("Input must be text.")

    confirmed_findings = detect_pii(text)

    review_candidates = []

    context_matches = list(
        PHONE_CONTEXT_PATTERN.finditer(text)
    )

    for match in REVIEW_NUMBER_PATTERN.finditer(text):

        value = match.group(0)
        digits = re.sub(r"\D", "", value)

        # Consider only number-like sequences with 8-15 digits.
        if not 8 <= len(digits) <= 15:
            continue

        start = match.start()
        end = match.end()

        # Skip numbers already detected as supported PII.
        already_detected = any(
            start < item["end"] and end > item["start"]
            for item in confirmed_findings
        )

        if already_detected:
            continue

        # Flag separated numbers or numbers near phone-related labels.
        has_separators = bool(
            re.search(r"[\s().-]", value)
        )

        has_phone_context = any(
            abs(context.start() - start) <= 40
            for context in context_matches
        )

        if not (has_separators or has_phone_context):
            continue

        review_candidates.append({
            "type": "POSSIBLE_PHONE",
            "value": value,
            "start": start,
            "end": end,
            "reason": (
                "Number-like sequence was not recognized "
                "as a supported phone format. Manual review required."
            )
        })

    return review_candidates
