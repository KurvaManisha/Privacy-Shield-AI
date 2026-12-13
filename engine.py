
from detector import detect_pii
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

    # Load current prompt version
    prompt = get_prompt()

    # Detect PII
    findings = detect_pii(text)

    # Redact detected information
    redaction = redact_text(text)

    # Validate redacted output
    validation = validate_redaction(
        redaction["redacted_text"]
    )

    # Convert findings into Pydantic models
    pii_findings = [
        PIIFinding(**finding)
        for finding in findings
    ]

    # Build final response
    response = RedactionResponse(
        status="success",
        prompt_version=prompt["version"],
        original_text=text,
        redacted_text=redaction["redacted_text"],
        total_detected=len(pii_findings),
        findings=pii_findings,
        is_valid=validation["is_valid"],
        errors=validation["errors"],
        uncertainty=(
            "Supports 10 PII pattern categories. "
            "Format detection does not guarantee "
            "document authenticity or identity verification."
        )
    )

    return response.model_dump()
