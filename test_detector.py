
from detector import detect_pii


# ============================================================
# PRIVACY SHIELD AI - PHONE DETECTION TESTS
# ============================================================

def test_phone_formats():

    valid_numbers = [
        "9876543210",
        "98765-43210",
        "98765 43210",
        "+91 9876543210",
        "+91-98765-43210",
        "(987) 654-3210",
        "(98765) 43210",
    ]

    for number in valid_numbers:

        findings = detect_pii(number)

        assert any(
            item["type"] == "PHONE"
            for item in findings
        ), f"Phone number not detected: {number}"


def test_invalid_phone_formats():

    invalid_numbers = [
        "76543210",
        "1234567890",
        "987654321",
        "12345",
    ]

    for number in invalid_numbers:

        findings = detect_pii(number)

        assert not any(
            item["type"] == "PHONE"
            for item in findings
        ), f"Invalid phone number detected: {number}"


def test_phone_inside_sentence():

    text = "Contact me at +91-98765-43210 today."

    findings = detect_pii(text)

    phone_findings = [
        item for item in findings
        if item["type"] == "PHONE"
    ]

    assert len(phone_findings) == 1


def test_phone_redaction():

    from redactor import redact_text

    text = "My phone is 98765-43210"

    result = redact_text(text)

    assert "98765-43210" not in result["redacted_text"]

    assert "[PHONE_REDACTED]" in result["redacted_text"]
