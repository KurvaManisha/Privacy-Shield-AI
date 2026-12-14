
from typing import Literal, List, Optional
from pydantic import BaseModel, Field


# ============================================================
# PRIVACY SHIELD AI - PII FINDING SCHEMA
# ============================================================

PIIType = Literal[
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
]


class PIIFinding(BaseModel):

    type: PIIType

    value: str

    start: int

    end: int


# ============================================================
# REDACTION RESPONSE SCHEMA
# ============================================================

class RedactionResponse(BaseModel):

    # Processing status
    status: str = "success"

    prompt_version: str

    original_text: str

    redacted_text: str

    total_detected: int

    findings: List[PIIFinding] = Field(default_factory=list)

    # Validation result
    is_valid: bool

    errors: List[str] = Field(default_factory=list)

    # Mentor feedback improvement
    review_status: Literal[
        "VALIDATED",
        "NEEDS_REVIEW"
    ] = "VALIDATED"

    needs_review: bool = False

    review_reason: Optional[str] = None

    remaining_findings: List[PIIFinding] = Field(
        default_factory=list
    )

    uncertainty: str = (
        "Detection supports 10 predefined PII categories. "
        "Pattern matching cannot guarantee complete detection, "
        "identity verification or document authenticity. "
        "Please manually review uncertain results."
    )
