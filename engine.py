
from detector import detect_pii, detect_review_candidates
from redactor import redact_text
from validator import validate_redaction
from prompt_manager import get_prompt
from schemas import PIIFinding, RedactionResponse


# ============================================================
# PRIVACY SHIELD AI - PROCESSING ENGINE
# ============================================================

def process_text(text):

    if not isinstance(text, str):
        raise TypeError("Input must be text.")

    if not text.strip():
        raise ValueError("Please enter text to analyze.")

    # Step 1: Load prompt version
    prompt = get_prompt()

    # Step 2: Detect confirmed PII in original text
    findings = detect_pii(text)

    # Step 3: Detect uncertain information in original text
    original_review_candidates = detect_review_candidates(text)

    # Step 4: Redact confirmed PII
    redaction = redact_text(text)

    # Step 5: Validate redacted output
    validation = validate_redaction(
        redaction["redacted_text"]
    )

    # Step 6: Combine original and validation review candidates
    all_review_candidates = []
    seen_candidates = set()

    candidates = (
        original_review_candidates
        + validation.get("review_candidates", [])
    )

    for candidate in candidates:

        candidate_key = (
            candidate["type"],
            candidate["value"]
        )

        if candidate_key not in seen_candidates:
            seen_candidates.add(candidate_key)
            all_review_candidates.append(candidate)

    # Step 7: Convert confirmed findings
    pii_findings = [
        PIIFinding(**finding)
        for finding in findings
    ]

    # Step 8: Convert remaining findings
    remaining_findings = [
        PIIFinding(**finding)
        for finding in validation.get(
            "remaining_findings", []
        )
    ]

    # Step 9: Determine final review status
    needs_review = (
        validation["needs_review"]
        or len(all_review_candidates) > 0
    )

    review_status = (
        "NEEDS_REVIEW" if needs_review else "VALIDATED"
    )

    review_reason = validation["review_reason"]

    if all_review_candidates and not review_reason:
        review_reason = (
            "Uncertain information requires manual review."
        )

    # Step 10: Build final response
    response = RedactionResponse(

        status="success",

        prompt_version=prompt["version"],

        original_text=text,

        redacted_text=redaction["redacted_text"],

        total_detected=len(pii_findings),

        findings=pii_findings,

        is_valid=not needs_review,

        errors=validation["errors"],

        review_status=review_status,

        needs_review=needs_review,

        review_reason=review_reason,

        remaining_findings=remaining_findings,

        uncertainty=(
            "Privacy Shield AI supports 10 predefined "
            "PII pattern categories. Detection uses "
            "pattern matching and may miss unusual formats. "
            "Unrecognized number-like sequences may be "
            "flagged for manual review. VALIDATED means "
            "no configured PII patterns or review candidates "
            "were found in the redacted output. "
            "This does not guarantee complete PII removal. "
            "Identity and document authenticity are not verified."
        )
    )

    # Step 11: Return response with review candidates
    result = response.model_dump()

    result["review_candidates"] = all_review_candidates

    return result
