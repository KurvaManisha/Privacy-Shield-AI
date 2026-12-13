
from detector import detect_pii


# ============================================================
# MULTI-CATEGORY REDACTION VALIDATOR
# ============================================================

SUPPORTED_PII = {
    "EMAIL",
    "PHONE",
    "AADHAAR",
    "PAN",
    "UPI_ID",
    "IFSC",
    "PASSPORT",
    "GSTIN",
    "IP_ADDRESS",
    "DATE_OF_BIRTH",
}


def validate_redaction(redacted_text):

    if not isinstance(redacted_text, str):
        raise TypeError("Redacted text must be a string.")

    # Scan the redacted output again
    remaining_findings = detect_pii(redacted_text)

    errors = []

    for finding in remaining_findings:

        if finding["type"] in SUPPORTED_PII:
            errors.append(
                f"Unredacted {finding['type']} detected."
            )

    return {
        "is_valid": len(errors) == 0,
        "errors": errors
    }
