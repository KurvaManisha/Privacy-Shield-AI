
import json
from datetime import datetime

import pandas as pd
import streamlit as st

from engine import process_text


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Privacy Shield AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #080f1f;
    color: #e5f0ff;
}

[data-testid="stSidebar"] {
    background: #0c172b;
    border-right: 1px solid #1e4562;
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #e5f0ff !important;
}

p, label, span {
    color: #c5d5e8;
}

div[data-testid="stMetric"] {
    background: #111f35;
    border: 1px solid #1e4562;
    padding: 20px;
    border-radius: 14px;
}

div[data-testid="stMetricValue"] {
    color: #36ddf5;
}

.stButton > button {
    background: linear-gradient(90deg, #087e9b, #16b6cf);
    color: white;
    border: none;
    border-radius: 9px;
    padding: 0.65rem 1.2rem;
    font-weight: 700;
    width: 100%;
}

.stButton > button:hover {
    background: #0798b8;
    color: white;
    border: 1px solid #36ddf5;
}

.stTextArea textarea {
    background: #111f35;
    color: #e5f0ff;
    border: 1px solid #24506d;
    border-radius: 10px;
}

.stTextInput input {
    background: #111f35;
    color: white;
}

div[data-testid="stAlert"] {
    background: #11243b;
    border: 1px solid #087e9b;
    border-radius: 12px;
}

div[data-testid="stTabs"] button {
    color: #b9d4e8;
}

hr {
    border-color: #1e4562;
}

.metric-card {
    background: #111f35;
    border: 1px solid #1e4562;
    border-radius: 14px;
    padding: 18px;
    margin-bottom: 12px;
}

.hero {
    background: linear-gradient(120deg, #102844, #102039);
    border: 1px solid #087e9b;
    border-radius: 18px;
    padding: 28px;
    margin-bottom: 24px;
}

.hero h1 {
    color: #36ddf5 !important;
    margin-bottom: 5px;
}

.small-muted {
    color: #91a9c2;
    font-size: 13px;
}

.status-good {
    color: #42e6a4;
    font-weight: bold;
}

.status-bad {
    color: #ff7777;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# SESSION STATE
# =====================================================

if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:
    st.markdown("# 🛡️ Privacy Shield AI")
    st.caption("INTELLIGENT PII PROTECTION")

    st.markdown("---")

    page = st.radio(
        "NAVIGATION",
        [
            "Command Center",
            "Smart Redaction",
            "PII Intelligence",
            "Security Center",
            "Audit Vault"
        ]
    )

    st.markdown("---")

    st.markdown("### 🟢 System Status")
    st.success("Protection Engine Active")

    st.markdown("### ⚙️ Configuration")
    st.caption("Prompt Version: v1.0")
    st.caption("Detection: Email & Phone")
    st.caption("Validation: Enabled")

    st.markdown("---")
    st.caption("Privacy Shield AI | GAI-053")


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def get_stats():
    history = st.session_state.history

    total_scans = len(history)
    total_pii = sum(item["total_detected"] for item in history)
    successful = sum(1 for item in history if item["is_valid"])

    return total_scans, total_pii, successful


def save_result(result):
    st.session_state.last_result = result

    # Store safe audit metadata only.
    # Do not store original text or detected PII values.
    audit_entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_detected": result["total_detected"],
        "is_valid": result["is_valid"],
        "prompt_version": result["prompt_version"],
        "status": result["status"]
    }

    st.session_state.history.insert(0, audit_entry)


def show_result(result):
    st.markdown("### 🔍 Scan Results")

    col1, col2, col3 = st.columns(3)

    col1.metric("PII Detected", result["total_detected"])
    col2.metric(
        "Validation",
        "PASS" if result["is_valid"] else "FAILED"
    )
    col3.metric("Prompt Version", result["prompt_version"])

    st.markdown("#### 🔐 Redacted Output")

    st.code(result["redacted_text"], language="text")

    st.download_button(
        "⬇️ Download Redacted Text",
        data=result["redacted_text"],
        file_name="redacted_output.txt",
        mime="text/plain",
        use_container_width=True
    )

    st.markdown("#### 📋 Detection Details")

    if result["findings"]:
        findings_df = pd.DataFrame(result["findings"])

        st.dataframe(
            findings_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No supported PII patterns detected.")

    if result["is_valid"]:
        st.success("Validation successful. No supported PII patterns remain.")
    else:
        st.error("Validation failed. Review the redacted output.")

    if result["errors"]:
        for error in result["errors"]:
            st.warning(error)

    st.caption(result["uncertainty"])

    safe_json = {
        "status": result["status"],
        "prompt_version": result["prompt_version"],
        "redacted_text": result["redacted_text"],
        "total_detected": result["total_detected"],
        "findings": result["findings"],
        "is_valid": result["is_valid"],
        "errors": result["errors"],
        "uncertainty": result["uncertainty"]
    }

    st.download_button(
        "⬇️ Download JSON Report",
        data=json.dumps(safe_json, indent=4),
        file_name="privacy_shield_report.json",
        mime="application/json",
        use_container_width=True
    )


# =====================================================
# COMMAND CENTER
# =====================================================

if page == "Command Center":

    st.markdown("""
    <div class="hero">
        <h1>🛡️ Privacy Shield AI</h1>
        <h3>Intelligent PII Detection & Redaction Platform</h3>
        <p>Protect sensitive information with automated detection,
        secure redaction and output validation.</p>
    </div>
    """, unsafe_allow_html=True)

    total_scans, total_pii, successful = get_stats()

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Scans", total_scans)
    c2.metric("PII Detected", total_pii)
    c3.metric("Successful Validations", successful)

    st.markdown("---")

    st.markdown("### ⚡ Quick Scan")

    quick_text = st.text_area(
        "Enter text to scan",
        placeholder="Example: Contact Rahul at rahul@gmail.com or 9876543210",
        height=180,
        key="quick_text"
    )

    if st.button("🚀 Analyze & Redact", key="quick_scan"):
        if not quick_text.strip():
            st.warning("Please enter some text first.")
        else:
            try:
                with st.spinner("Analyzing sensitive information..."):
                    result = process_text(quick_text)

                save_result(result)
                st.success("Analysis completed successfully!")
                show_result(result)

            except Exception as e:
                st.error(f"Processing error: {e}")


# =====================================================
# SMART REDACTION
# =====================================================

elif page == "Smart Redaction":

    st.title("🔐 Smart Redaction")
    st.caption("Detect and mask sensitive information automatically.")

    input_text = st.text_area(
        "Input Text",
        placeholder="Paste your text here...",
        height=250,
        key="redaction_input"
    )

    if st.button("🔍 Detect & Redact"):

        if not input_text.strip():
            st.warning("Please enter text before scanning.")

        else:
            try:
                with st.spinner("Scanning for sensitive information..."):
                    result = process_text(input_text)

                save_result(result)

                st.success("Redaction completed!")
                show_result(result)

            except Exception as e:
                st.error(f"Unable to process text: {e}")

    if st.session_state.last_result:
        st.markdown("---")
        st.markdown("### Previous Scan Result")
        show_result(st.session_state.last_result)


# =====================================================
# PII INTELLIGENCE
# =====================================================

elif page == "PII Intelligence":

    st.title("🧠 PII Intelligence")
    st.caption("Understand the types of sensitive information detected.")

    total_scans, total_pii, successful = get_stats()

    st.metric("Total PII Findings", total_pii)

    if st.session_state.last_result:

        findings = st.session_state.last_result["findings"]

        if findings:
            df = pd.DataFrame(findings)

            type_counts = df["type"].value_counts()

            st.markdown("### PII Distribution")

            st.bar_chart(type_counts)

            st.markdown("### Detection Details")
            st.dataframe(df, use_container_width=True, hide_index=True)

        else:
            st.info("No PII detected in the latest scan.")

    else:
        st.info("Run a scan to view PII intelligence.")


# =====================================================
# SECURITY CENTER
# =====================================================

elif page == "Security Center":

    st.title("🛡️ Security Center")
    st.caption("System configuration and validation status.")

    st.markdown("### System Components")

    components = [
        ("PII Detection Engine", "Active"),
        ("Redaction Engine", "Active"),
        ("Output Validation", "Active"),
        ("Prompt Manager", "v1.0"),
        ("Structured Output", "Pydantic"),
        ("Audit Logging", "Session Based")
    ]

    for component, status in components:
        col1, col2 = st.columns([3, 1])

        col1.write(component)
        col2.success(status)

    st.markdown("---")

    st.markdown("### Supported PII Categories")

    st.info("📧 EMAIL — Email address detection and masking")
    st.info("📱 PHONE — Indian 10-digit phone number detection and masking")

    st.markdown("---")

    st.markdown("### Security Principles")

    st.write("- User-provided text is treated as data.")
    st.write("- Detected email addresses are masked.")
    st.write("- Detected phone numbers are masked.")
    st.write("- Redacted output is validated.")
    st.write("- Original input is not stored in audit history.")
    st.write("- Detection is limited to supported patterns.")


# =====================================================
# AUDIT VAULT
# =====================================================

elif page == "Audit Vault":

    st.title("📁 Audit Vault")
    st.caption("Privacy-safe session activity records.")

    history = st.session_state.history

    if history:

        audit_df = pd.DataFrame(history)

        st.dataframe(
            audit_df,
            use_container_width=True,
            hide_index=True
        )

        csv_data = audit_df.to_csv(index=False)

        st.download_button(
            "⬇️ Download Audit CSV",
            data=csv_data,
            file_name="privacy_shield_audit.csv",
            mime="text/csv"
        )

        if st.button("🗑️ Clear Audit History"):
            st.session_state.history = []
            st.session_state.last_result = None
            st.rerun()

    else:
        st.info("No audit activity available yet.")

    st.markdown("---")

    st.caption(
        "Audit records contain scan metadata only. "
        "Original text and detected PII values are not stored in this history."
    )


# =====================================================
# FOOTER
# =====================================================

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:#91a9c2; padding:15px;">
        🛡️ <b>Privacy Shield AI</b><br>
        Intelligent PII Protection | GAI-053<br>
        <small>Secure • Detect • Redact • Validate</small>
    </div>
    """,
    unsafe_allow_html=True
)
