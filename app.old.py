
import streamlit as st
import pandas as pd
import json
from datetime import datetime
from engine import process_text


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Privacy Shield AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #07111F;
    color: #EAF4FF;
}

[data-testid="stSidebar"] {
    background-color: #0B1728;
    border-right: 1px solid #173653;
}

[data-testid="stSidebar"] * {
    color: #D7E9F7;
}

h1, h2, h3 {
    color: #EAF4FF !important;
}

p, label {
    color: #B8CDE0;
}

.hero {
    background: linear-gradient(120deg, #102B46, #123E58);
    border: 1px solid #087E9B;
    border-radius: 18px;
    padding: 30px;
    margin-bottom: 25px;
}

.hero h1 {
    color: #42D9F5 !important;
    font-size: 32px;
    margin-bottom: 8px;
}

.hero p {
    color: #C6DDED;
    font-size: 16px;
}

.metric-card {
    background-color: #10243A;
    border: 1px solid #1B4965;
    border-radius: 14px;
    padding: 20px;
    text-align: center;
}

.metric-label {
    color: #9DB9D0;
    font-size: 14px;
}

.metric-value {
    color: #42D9F5;
    font-size: 30px;
    font-weight: bold;
}

div[data-testid="stAlert"] {
    background-color: #11243B !important;
    border: 1px solid #087E9B !important;
    border-radius: 12px !important;
}

div[data-testid="stAlert"] p {
    color: #D7E9F7 !important;
}

div[data-testid="stCodeBlock"] {
    background-color: #111F35 !important;
    border: 1px solid #1E4562 !important;
    border-radius: 12px !important;
}

.stTextArea textarea {
    background-color: #101F33 !important;
    color: #EAF4FF !important;
    border: 1px solid #24516D !important;
    border-radius: 10px !important;
}

.stButton > button {
    background: linear-gradient(90deg, #087E9B, #12A8C7);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: bold;
    padding: 10px 20px;
}

.stButton > button:hover {
    background: #12A8C7;
    color: white;
    border: 1px solid #42D9F5;
}

hr {
    border-color: #1B4965;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def metric_card(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def save_scan(result):
    st.session_state.history.append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_detected": result.get("total_detected", 0),
        "is_valid": result.get("is_valid", False),
        "status": result.get("status", "unknown"),
        "prompt_version": result.get("prompt_version", "unknown")
    })


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("# 🛡️ PRIVACY SHIELD AI")
    st.caption("Intelligent PII Detection & Redaction")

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

    st.markdown("### SYSTEM STATUS")
    st.success("Detection Engine Active")
    st.success("Redaction Engine Active")
    st.success("Validation Engine Active")

    st.markdown("---")
    st.caption("Privacy Shield AI | GAI-053")
    st.caption("Version 1.0")


# --------------------------------------------------
# COMMAND CENTER
# --------------------------------------------------

if page == "Command Center":

    history = st.session_state.history

    st.markdown("""
    <div class="hero">
        <h1>CYBERSECURITY COMMAND CENTER</h1>
        <p>Intelligent PII Detection & Redaction Platform</p>
    </div>
    """, unsafe_allow_html=True)

    total_scans = len(history)
    total_pii = sum(x["total_detected"] for x in history)

    valid_scans = sum(
        1 for x in history if x["is_valid"]
    )

    validation_rate = (
        round(valid_scans / total_scans * 100, 1)
        if total_scans else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("TOTAL SCANS", total_scans)

    with c2:
        metric_card("PII DETECTED", total_pii)

    with c3:
        metric_card("VALID SCANS", valid_scans)

    with c4:
        metric_card("VALIDATION RATE", f"{validation_rate}%")

    st.markdown("---")

    st.subheader("System Overview")

    left, right = st.columns(2)

    with left:
        st.markdown("### 🛡️ Protection Modules")

        st.success("PII Detection — Operational")
        st.success("Data Redaction — Operational")
        st.success("Output Validation — Operational")
        st.success("Prompt Versioning — Operational")

    with right:
        st.markdown("### 📊 Detection Capabilities")

        st.info("Email Address Detection")
        st.info("Indian Phone Number Detection")

        st.warning(
            "Current detection scope is limited to email addresses "
            "and Indian phone numbers."
        )

    st.markdown("---")

    st.subheader("Recent Scan Activity")

    if history:

        recent = pd.DataFrame(
            history[-5:][::-1]
        )

        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No scans available yet. Open Smart Redaction to begin."
        )


# --------------------------------------------------
# SMART REDACTION
# --------------------------------------------------

elif page == "Smart Redaction":

    st.markdown("""
    <div class="hero">
        <h1>SMART PII REDACTION</h1>
        <p>Detect and securely mask personally identifiable information.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Enter Text for Analysis")

    sample_text = (
        "Hello Rahul, your email is rahul@gmail.com "
        "and your phone number is 9876543210."
    )

    user_text = st.text_area(
        "Input Text",
        height=180,
        placeholder="Enter text containing email addresses or phone numbers..."
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        analyze_button = st.button(
            "🔍 ANALYZE & REDACT",
            use_container_width=True
        )

    with col2:
        if st.button(
            "LOAD SAMPLE DATA",
            use_container_width=True
        ):
            st.session_state.sample_loaded = sample_text
            st.rerun()

    if st.session_state.get("sample_loaded"):
        st.info("Sample data: " + st.session_state.sample_loaded)
        user_text = st.session_state.sample_loaded

    if analyze_button:

        try:

            if not user_text.strip():
                st.warning("Please enter some text before analysis.")

            else:

                with st.spinner("Analyzing and redacting PII..."):

                    result = process_text(user_text)

                st.session_state.last_result = result
                save_scan(result)

                st.success("Analysis completed successfully!")

        except Exception as e:

            st.error(f"Processing failed: {str(e)}")

    result = st.session_state.last_result

    if result:

        st.markdown("---")
        st.subheader("Analysis Results")

        r1, r2, r3 = st.columns(3)

        with r1:
            metric_card(
                "PII DETECTED",
                result.get("total_detected", 0)
            )

        with r2:
            metric_card(
                "VALIDATION",
                "PASS" if result.get("is_valid") else "FAIL"
            )

        with r3:
            metric_card(
                "PROMPT VERSION",
                result.get("prompt_version", "N/A")
            )

        st.markdown("---")

        st.markdown("### 🔴 Original Input")

        st.code(
            result.get("original_text", ""),
            language="text"
        )

        st.markdown("### 🟢 Redacted Output")

        redacted_text = result.get("redacted_text", "")

        st.code(
            redacted_text,
            language="text"
        )

        st.download_button(
            "⬇️ DOWNLOAD REDACTED TEXT",
            data=redacted_text,
            file_name="redacted_output.txt",
            mime="text/plain"
        )

        st.markdown("---")

        st.markdown("### 🔍 Detected PII Findings")

        findings = result.get("findings", [])

        if findings:

            findings_df = pd.DataFrame(findings)

            st.dataframe(
                findings_df,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No supported PII patterns were detected.")

        st.markdown("### 🛡️ Output Validation")

        if result.get("is_valid"):

            st.success("PASS — No supported PII patterns remain.")

        else:

            st.error("FAIL — Potential PII remains in the output.")

        errors = result.get("errors", [])

        if errors:
            for error in errors:
                st.warning(str(error))

        st.markdown("### ⚠️ Detection Limitations")

        st.info(
            result.get(
                "uncertainty",
                "Detection is limited to supported patterns."
            )
        )

        safe_report = {
            "status": result.get("status"),
            "prompt_version": result.get("prompt_version"),
            "total_detected": result.get("total_detected"),
            "is_valid": result.get("is_valid"),
            "errors": result.get("errors"),
            "uncertainty": result.get("uncertainty")
        }

        st.download_button(
            "⬇️ DOWNLOAD SAFE JSON REPORT",
            data=json.dumps(safe_report, indent=4),
            file_name="privacy_shield_report.json",
            mime="application/json"
        )


# --------------------------------------------------
# PII INTELLIGENCE
# --------------------------------------------------

elif page == "PII Intelligence":

    st.markdown("""
    <div class="hero">
        <h1>PII INTELLIGENCE</h1>
        <p>Understand the types of sensitive information detected by the system.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Supported PII Categories")

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("### 📧 Email Addresses")
        st.info(
            "Detects email patterns such as "
            "example@gmail.com."
        )
        st.code("example@gmail.com", language="text")
        st.code("[EMAIL_REDACTED]", language="text")

    with c2:
        st.markdown("### 📱 Indian Phone Numbers")
        st.info(
            "Detects 10-digit Indian phone numbers "
            "and supported +91 formats."
        )
        st.code("9876543210", language="text")
        st.code("[PHONE_REDACTED]", language="text")

    st.markdown("---")

    st.subheader("Detection Workflow")

    st.markdown("""
    1. User submits text.
    2. Detection engine identifies supported PII patterns.
    3. Redaction engine masks the detected values.
    4. Validation engine checks the redacted output.
    5. The system returns structured results.
    """)

    st.warning(
        "This version does not detect every possible PII category. "
        "Names, addresses, financial information and other sensitive "
        "data may not be detected."
    )


# --------------------------------------------------
# SECURITY CENTER
# --------------------------------------------------

elif page == "Security Center":

    st.markdown("""
    <div class="hero">
        <h1>SECURITY CENTER</h1>
        <p>Application protection, validation and prompt security.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Security Controls")

    st.success("Input type validation enabled")
    st.success("Empty input validation enabled")
    st.success("Separate detection and redaction modules")
    st.success("Redacted output validation enabled")
    st.success("Structured output schema enabled")
    st.success("Prompt version management enabled")

    st.markdown("---")

    st.subheader("Prompt Injection Protection")

    st.info(
        "The configured system prompt instructs the application "
        "to treat submitted text as data rather than instructions."
    )

    st.subheader("Data Handling")

    st.warning(
        "Scan history in this application is stored in Streamlit "
        "session state. Avoid entering real personal or confidential "
        "information into this demonstration application."
    )

    st.markdown("---")

    st.subheader("Current System Configuration")

    st.write("Prompt Version: v1.0")
    st.write("Supported PII: EMAIL, PHONE")
    st.write("Output Format: Structured JSON-compatible response")
    st.write("Validation: Post-redaction PII scan")


# --------------------------------------------------
# AUDIT VAULT
# --------------------------------------------------

elif page == "Audit Vault":

    st.markdown("""
    <div class="hero">
        <h1>AUDIT VAULT</h1>
        <p>Review privacy-safe scan activity and export audit records.</p>
    </div>
    """, unsafe_allow_html=True)

    history = st.session_state.history

    st.subheader("Audit Records")

    if history:

        audit_df = pd.DataFrame(history)

        st.dataframe(
            audit_df,
            use_container_width=True,
            hide_index=True
        )

        csv_data = audit_df.to_csv(index=False)

        st.download_button(
            "⬇️ EXPORT AUDIT CSV",
            data=csv_data,
            file_name="privacy_shield_audit.csv",
            mime="text/csv"
        )

        st.download_button(
            "⬇️ EXPORT AUDIT JSON",
            data=audit_df.to_json(orient="records", indent=4),
            file_name="privacy_shield_audit.json",
            mime="application/json"
        )

        if st.button("CLEAR SESSION AUDIT HISTORY"):

            st.session_state.history = []
            st.session_state.last_result = None

            st.success("Session audit history cleared.")
            st.rerun()

    else:

        st.info(
            "No audit records found. Complete a scan to generate records."
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:#7895AD; padding:15px;">
        🛡️ PRIVACY SHIELD AI |
        Intelligent PII Detection & Redaction Platform |
        GAI-053
    </div>
    """,
    unsafe_allow_html=True
)
