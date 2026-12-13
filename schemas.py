
from typing import Literal, List
from pydantic import BaseModel, Field


# ============================================================
# PII FINDING SCHEMA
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

    status: str = "success"

    prompt_version: str

    original_text: str

    redacted_text: str

    total_detected: int

    findings: List[PIIFinding] = Field(default_factory=list)

    is_valid: bool

    errors: List[str] = Field(default_factory=list)

    uncertainty: str = (
        "Detection supports email, phone, Aadhaar, PAN, "
        "UPI ID, IFSC, passport, GSTIN, IP address "
        "and date of birth patterns. Format matching "
        "does not guarantee identity or document authenticity."
    )
