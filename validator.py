
from detector import detect_pii, detect_review_candidates


# ============================================================
# PRIVACY SHIELD AI - MULTI-CATEGORY REDACTION VALIDATOR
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

    # Scan redacted output for confirmed PII
    remaining_findings = detect_pii(redacted_text)

    # Scan for suspicious, unrecognized number formats
    review_candidates = detect_review_candidates(redacted_text)

    errors = []

    for finding in remaining_findings:

        if finding["type"] in SUPPORTED_PII:
            errors.append(
                f"Unredacted {finding['type']} detected."
            )

    # Determine whether manual review is needed
    needs_review = (
        len(errors) > 0 or len(review_candidates) > 0
    )

    is_valid = not needs_review

    if needs_review:

        status = "NEEDS_REVIEW"

        reasons = []

        if errors:
            reasons.append(
                "Potential supported PII remains in the output."
            )

        if review_candidates:
            reasons.append(
                "Uncertain number-like information requires manual review."
            )

        review_reason = " ".join(reasons)

    else:

        status = "VALIDATED"
        review_reason = None

    return {
        "is_valid": is_valid,
        "errors": errors,
        "status": status,
        "needs_review": needs_review,
        "review_reason": review_reason,
        "remaining_findings": remaining_findings,
        "review_candidates": review_candidates
    }
