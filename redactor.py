
from detector import detect_pii


# ============================================================
# PRIVACY SHIELD AI - PII REDACTION ENGINE
# ============================================================

REDACTION_LABELS = {
    "EMAIL": "[EMAIL_REDACTED]",
    "PHONE": "[PHONE_REDACTED]",
    "AADHAAR": "[AADHAAR_REDACTED]",
    "PAN": "[PAN_REDACTED]",
    "UPI_ID": "[UPI_REDACTED]",
    "IFSC": "[IFSC_REDACTED]",
    "PASSPORT": "[PASSPORT_REDACTED]",
    "GSTIN": "[GSTIN_REDACTED]",
    "IP_ADDRESS": "[IP_REDACTED]",
    "DATE_OF_BIRTH": "[DOB_REDACTED]",
}


def redact_text(text):

    if not isinstance(text, str):
        raise TypeError("Input must be text.")

    if not text.strip():
        raise ValueError("Please enter text to redact.")

    # Step 1: Detect PII
    findings = detect_pii(text)

    # Step 2: Replace detected PII from right to left
    redacted_text = text

    for finding in sorted(
        findings,
        key=lambda item: item["start"],
        reverse=True
    ):

        pii_type = finding["type"]

        placeholder = REDACTION_LABELS.get(
            pii_type,
            "[PII_REDACTED]"
        )

        start = finding["start"]
        end = finding["end"]

        redacted_text = (
            redacted_text[:start]
            + placeholder
            + redacted_text[end:]
        )

    # Step 3: Return redaction results
    return {
        "original_text": text,
        "redacted_text": redacted_text,
        "total_detected": len(findings),
        "findings": findings,
        "redaction_success": len(findings) > 0
    }
