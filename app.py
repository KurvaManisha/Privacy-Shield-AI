
import json
from datetime import datetime

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from engine import process_text


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Privacy Shield AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. CUSTOM DARK CYBERSECURITY THEME
# ============================================================

st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at 80% 5%, #102b50 0%, transparent 30%),
        linear-gradient(135deg, #020817, #07182e 60%, #020817);
    color: #eaf6ff;
}

[data-testid="stHeader"] {
    background: rgba(2, 8, 23, 0.95);
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #061a35, #020d1d);
    border-right: 1px solid #12618d;
}

[data-testid="stSidebar"] * {
    color: #eaf6ff !important;
}

.block-container {
    padding-top: 1.5rem;
    max-width: 1550px;
}

h1, h2, h3, h4, p, label {
    color: #eaf6ff;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #0c294a, #071a32);
    border: 1px solid #17618d;
    border-radius: 14px;
    padding: 18px;
}

[data-testid="stMetricLabel"] {
    color: #a9c9e3 !important;
}

[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-weight: 900;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(145deg, #0b2340, #07172d);
    border: 1px solid #174b70;
    border-radius: 16px;
    padding: 12px;
}

.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(90deg, #00bce9, #00e4f4);
    color: #00172b !important;
    border: none;
    border-radius: 10px;
    font-weight: 800;
    min-height: 42px;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #75f2ff;
    color: #00172b !important;
}

[data-testid="stTextArea"] textarea,
[data-testid="stTextInput"] input {
    background: #061a34 !important;
    color: white !important;
    border: 1px solid #17628e !important;
    border-radius: 10px;
}

.hero {
    background:
        radial-gradient(circle at 85% 45%, rgba(0,190,255,.24), transparent 30%),
        linear-gradient(110deg, #082d60, #061b3c 65%, #03132b);
    border: 1px solid #08b9ed;
    border-radius: 18px;
    padding: 26px 30px;
    margin-bottom: 22px;
    box-shadow: 0 0 25px rgba(0,178,255,.12);
}

.hero-tag {
    color: #55eaff;
    font-size: 10px;
    font-weight: 900;
    letter-spacing: 3px;
}

.hero-title {
    color: white;
    font-size: 29px;
    font-weight: 900;
    margin: 10px 0;
}

.hero-subtitle {
    color: #a8d8ef;
    font-size: 13px;
}

.section-heading {
    color: #54eaff;
    font-size: 17px;
    font-weight: 900;
    margin: 20px 0 12px;
}

.small-muted {
    color: #9bb9d2;
    font-size: 11px;
}

.footer {
    text-align: center;
    color: #7295b2;
    font-size: 10px;
    letter-spacing: 2px;
    padding: 25px 0;
}

div[data-testid="stAlert"] {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. SESSION STATE
# ============================================================

if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None

if "scan_counter" not in st.session_state:
    st.session_state.scan_counter = 0


# ============================================================
# 4. COMMON HELPER FUNCTIONS
# ============================================================

def show_hero(title, subtitle):
    st.markdown(f"""
    <div class="hero">
        <div class="hero-tag">
            PRIVACY SHIELD AI / SECURITY OPERATIONS
        </div>
        <div class="hero-title">🛡️ {title}</div>
        <div class="hero-subtitle">{subtitle}</div>
    </div>
    """, unsafe_allow_html=True)


def show_section(title, subtitle=None):
    st.markdown(
        f'<div class="section-heading">{title}</div>',
        unsafe_allow_html=True
    )

    if subtitle:
        st.caption(subtitle)


def show_footer():
    st.markdown("""
    <div class="footer">
        PRIVACY SHIELD AI · INTELLIGENT DATA PROTECTION · VERSION 1.0
    </div>
    """, unsafe_allow_html=True)


def run_scan(source_text):

    result = process_text(source_text)

    if not isinstance(result, dict):
        raise ValueError("Detection engine returned an invalid response.")

    required = [
        "redacted_text",
        "total_detected",
        "findings",
        "is_valid",
        "prompt_version"
    ]

    missing = [key for key in required if key not in result]

    if missing:
        raise ValueError(
            "Detection engine response is missing: "
            + ", ".join(missing)
        )

    categories = [
        item.get("type", "UNKNOWN")
        for item in result.get("findings", [])
    ]

    record = {
        "scan_id": st.session_state.scan_counter + 1,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_detected": int(result["total_detected"]),
        "is_valid": bool(result["is_valid"]),
        "prompt_version": result["prompt_version"],
        "categories": categories
    }

    st.session_state.scan_counter += 1
    st.session_state.history.append(record)
    st.session_state.last_result = result

    return result


def get_category_counts(history):

    counts = {}

    for record in history:
        for category in record.get("categories", []):
            counts[category] = counts.get(category, 0) + 1

    return counts


def get_statistics():

    history = st.session_state.history

    total_scans = len(history)

    total_pii = sum(
        item["total_detected"]
        for item in history
    )

    validated = sum(
        1 for item in history
        if item["is_valid"]
    )

    failed = total_scans - validated

    rate = (
        validated / total_scans * 100
        if total_scans else 0
    )

    return {
        "total_scans": total_scans,
        "total_pii": total_pii,
        "validated": validated,
        "failed": failed,
        "rate": rate
    }


def show_findings(findings):

    if not findings:
        st.info("No supported PII patterns were detected.")
        return

    rows = []

    for item in findings:
        rows.append({
            "PII Category": item.get("type", "UNKNOWN"),
            "Start Position": item.get("start", ""),
            "End Position": item.get("end", ""),
            "Status": "Redacted"
        })

    st.dataframe(
        pd.DataFrame(rows),
        use_container_width=True,
        hide_index=True
    )


def safe_json_report(result):

    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "prompt_version": result.get("prompt_version", "unknown"),
        "redacted_text": result["redacted_text"],
        "total_detected": result["total_detected"],
        "findings": [
            {
                "type": item.get("type", "UNKNOWN"),
                "start": item.get("start", ""),
                "end": item.get("end", "")
            }
            for item in result.get("findings", [])
        ],
        "is_valid": result["is_valid"],
        "errors": result.get("errors", []),
        "uncertainty": result.get("uncertainty", "")
    }


# ============================================================
# 5. CHART DESIGN HELPER
# ============================================================

def chart_style(fig, ax, title):

    fig.patch.set_facecolor("#0b2340")
    ax.set_facecolor("#0b2340")

    ax.set_title(
        title,
        color="#55eaff",
        fontsize=12,
        fontweight="bold",
        pad=15
    )

    ax.tick_params(colors="#c5d9ed", labelsize=9)

    for spine in ax.spines.values():
        spine.set_color("#315575")


# ============================================================
# 6. DETECTION OVERVIEW LINE GRAPH
# ============================================================

def render_detection_chart(history):

    if history:

        labels = [
            f"#{x['scan_id']}"
            for x in history[-10:]
        ]

        values = [
            x["total_detected"]
            for x in history[-10:]
        ]

        subtitle = "ACTUAL SCAN DATA"

    else:

        labels = [
            "Demo 1", "Demo 2", "Demo 3", "Demo 4", "Demo 5"
        ]

        values = [2, 5, 3, 7, 4]

        subtitle = "ILLUSTRATIVE DEMO PREVIEW"

    fig, ax = plt.subplots(figsize=(8, 3.2))

    chart_style(fig, ax, "PII DETECTION TREND")

    ax.plot(
        labels,
        values,
        marker="o",
        linewidth=2.8,
        markersize=7,
        color="#22d3ee"
    )

    ax.fill_between(
        labels,
        values,
        color="#22d3ee",
        alpha=0.15
    )

    ax.set_ylabel("PII Findings", color="#c5d9ed")
    ax.grid(axis="y", alpha=0.2, color="#8bbbdc")

    ax.text(
        0.98,
        0.93,
        subtitle,
        transform=ax.transAxes,
        ha="right",
        color="#9bb9d2",
        fontsize=8
    )

    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


# ============================================================
# 7. PII CATEGORY DONUT GRAPH
# ============================================================

def render_category_donut(counts):

    if counts:

        labels = list(counts.keys())
        values = list(counts.values())

        subtitle = "ACTUAL DETECTED CATEGORIES"

    else:

        labels = ["Email", "Phone", "Aadhaar", "PAN"]
        values = [4, 3, 2, 1]

        subtitle = "ILLUSTRATIVE DEMO PREVIEW"

    fig, ax = plt.subplots(figsize=(6, 3.5))

    fig.patch.set_facecolor("#0b2340")
    ax.set_facecolor("#0b2340")

    wedges, _ = ax.pie(
        values,
        startangle=90,
        wedgeprops={
            "width": 0.38,
            "edgecolor": "#0b2340",
            "linewidth": 2
        }
    )

    ax.text(
        0,
        0,
        str(sum(values)),
        ha="center",
        va="center",
        color="white",
        fontsize=22,
        fontweight="bold"
    )

    ax.legend(
        wedges,
        labels,
        loc="center left",
        bbox_to_anchor=(0.92, 0.5),
        frameon=False,
        labelcolor="white",
        fontsize=9
    )

    ax.text(
        0.5,
        -0.08,
        subtitle,
        transform=ax.transAxes,
        ha="center",
        color="#9bb9d2",
        fontsize=8
    )

    ax.axis("equal")

    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


# ============================================================
# 8. THREAT INTELLIGENCE GRAPH
# ============================================================

def render_threat_chart(history):

    if history:

        recent = history[-8:]

        labels = [
            f"#{x['scan_id']}"
            for x in recent
        ]

        validated = [
            1 if x["is_valid"] else 0
            for x in recent
        ]

        review = [
            0 if x["is_valid"] else 1
            for x in recent
        ]

        subtitle = "ACTUAL VALIDATION RESULTS"

    else:

        labels = ["Demo 1", "Demo 2", "Demo 3", "Demo 4"]
        validated = [1, 1, 0, 1]
        review = [0, 0, 1, 0]

        subtitle = "ILLUSTRATIVE DEMO PREVIEW"

    x = list(range(len(labels)))
    width = 0.36

    fig, ax = plt.subplots(figsize=(6, 3.0))

    chart_style(fig, ax, "VALIDATION SIGNAL BY SCAN")

    ax.bar(
        [i - width / 2 for i in x],
        validated,
        width,
        label="Validated",
        color="#22d3ee"
    )

    ax.bar(
        [i + width / 2 for i in x],
        review,
        width,
        label="Review",
        color="#fb7185"
    )

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 1.5)

    ax.set_ylabel("Scan status", color="#c5d9ed")

    ax.legend(
        facecolor="#0b2340",
        edgecolor="#315575",
        labelcolor="white",
        fontsize=8
    )

    ax.text(
        0.98,
        0.93,
        subtitle,
        transform=ax.transAxes,
        ha="right",
        color="#9bb9d2",
        fontsize=7
    )

    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


# ============================================================
# 9. PRIVACY PROTECTION BAR GRAPH
# ============================================================

def render_privacy_chart(counts):

    if counts:

        labels = list(counts.keys())
        values = list(counts.values())

        subtitle = "ACTUAL DETECTED CATEGORIES"

    else:

        labels = ["Email", "Phone", "Aadhaar", "PAN"]
        values = [4, 3, 2, 1]

        subtitle = "ILLUSTRATIVE DEMO PREVIEW"

    fig, ax = plt.subplots(figsize=(6, 3.5))

    chart_style(fig, ax, "PII CATEGORY ANALYSIS")

    bars = ax.barh(
        labels,
        values,
        color="#22d3ee",
        height=0.55
    )

    ax.set_xlabel("Number of findings", color="#c5d9ed")
    ax.grid(axis="x", alpha=0.2, color="#8bbbdc")
    ax.set_axisbelow(True)

    for bar in bars:

        ax.text(
            bar.get_width() + 0.05,
            bar.get_y() + bar.get_height() / 2,
            str(int(bar.get_width())),
            va="center",
            color="white",
            fontsize=9
        )

    ax.text(
        0.98,
        0.93,
        subtitle,
        transform=ax.transAxes,
        ha="right",
        color="#9bb9d2",
        fontsize=7
    )

    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


# ============================================================
# 10. SECURITY SCORE GAUGE
# ============================================================

def render_security_gauge(stats):

    if stats["total_scans"]:

        score = stats["rate"]
        label = "ACTUAL VALIDATION RATE"

    else:

        score = 92
        label = "DEMO PREVIEW — NOT A REAL SCORE"

    score = max(0, min(100, float(score)))

    fig, ax = plt.subplots(
        figsize=(5, 3.2),
        subplot_kw={"aspect": "equal"}
    )

    fig.patch.set_facecolor("#0b2340")
    ax.set_facecolor("#0b2340")

    ax.pie(
        [score, 100 - score],
        startangle=90,
        counterclock=False,
        colors=["#22d3ee", "#173b5b"],
        wedgeprops={
            "width": 0.23,
            "edgecolor": "#0b2340"
        }
    )

    ax.text(
        0,
        0.08,
        f"{score:.0f}%",
        ha="center",
        va="center",
        color="white",
        fontsize=27,
        fontweight="bold"
    )

    ax.text(
        0,
        -0.23,
        "SECURITY VALIDATION",
        ha="center",
        va="center",
        color="#9bb9d2",
        fontsize=8
    )

    ax.set_title(
        "SECURITY SCORE",
        color="#55eaff",
        fontsize=12,
        fontweight="bold"
    )

    ax.axis("equal")

    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)

    st.caption(label)

    plt.close(fig)


# ============================================================
# 11. SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.markdown("""
<div style="background: linear-gradient(180deg, #0a1e3c 0%, #081a38 100%); padding: 22px 15px 22px 15px; text-align: center;">
    <div style="font-size: 42px; line-height: 1; margin-bottom: 12px;">🛡️</div>
    <div style="font-size: 30px; font-weight: 900; color: white; letter-spacing: 2px; line-height: 1.1;">PRIVACY</div>
    <div style="font-size: 30px; font-weight: 900; color: white; letter-spacing: 2px; line-height: 1.1;">SHIELD AI</div>
    <div style="margin-top: 8px; font-size: 15px; font-weight: 700; color: #e2e8f0;">Intelligent Data Protection</div>
</div>
""", unsafe_allow_html=True)
    st.divider()

    # NAVIGATION
    page = st.radio(
        "MAIN NAVIGATION",
        [
            "Command Center",
            "Smart Redaction",
            "PII Intelligence",
            "Security Center",
            "Audit Vault"
        ],
        key="main_navigation",
        label_visibility="collapsed"
    )

    st.divider()

        # SYSTEM STATUS - SAME AS PHOTO
    st.markdown("""
    <div style="
        background: linear-gradient(180deg, #0b2b55 0%, #081f3d 60%, #061633 100%);
        border: 1px solid #1e9fff;
        border-radius: 18px;
        padding: 22px 20px 95px 20px;
        margin-top: 12px;
    ">
        <div style="display: flex; align-items: center; gap: 10px;">
            <span style="width: 20px; height: 20px; background: radial-gradient(circle at 30% 30%, #d6ffdc, #4ade80 60%, #22c55e); border-radius: 50%; display: inline-block; box-shadow: 0 0 10px #4ade80;"></span>
            <span style="font-size: 19px; font-weight: 800; color: white;">System Status</span>
        </div>
        <div style="margin-top: 22px; font-size: 26px; font-weight: 900; color: white;">Operational</div>
        <div style="margin-top: 6px; font-size: 15px; font-weight: 600; color: #e2e8f0;">Application interface active</div>
    </div>
    """, unsafe_allow_html=True)

    # YOUR PRIVACY - SAME AS PHOTO
    st.markdown("""
    <div style="
        background: linear-gradient(180deg, #0e2f5e 0%, #0a2450 50%, #071a3a 100%);
        border: 1px solid #1e9fff;
        border-radius: 18px;
        padding: 26px 18px 24px 18px;
        margin-top: 14px;
        text-align: center;
    ">
        <div style="font-size: 58px; line-height: 1;">🔐</div>
        <div style="margin-top: 16px; font-size: 23px; font-weight: 800; color: white; line-height: 1.4;">Your Privacy.</div>
        <div style="font-size: 23px; font-weight: 800; color: white; line-height: 1.4;">Your Priority.</div>
        <div style="margin-top: 8px; font-size: 15px; font-weight: 600; color: #e2e8f0;">Privacy Shield AI</div>
    </div>
    <div style="text-align: center; margin-top: 8px; font-size: 13px; font-weight: 800; color: white; letter-spacing: 0.5px;">VERSION 1.0.0</div>
    """, unsafe_allow_html=True)
    


# ============================================================
# 12. COMMAND CENTER DASHBOARD
# ============================================================

if page == "Command Center":

    stats = get_statistics()
    history = st.session_state.history
    counts = get_category_counts(history)

    show_hero(
        "PRIVACY SHIELD AI",
        "Advanced Personal Information Detection & Redaction | "
        "Detect · Protect · Validate"
    )

    # TOP METRICS

    show_section(
        "◈ SECURITY OVERVIEW",
        "Live metrics from completed scans."
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("📡 TOTAL SCANS", stats["total_scans"])
    c2.metric("🔍 PII DETECTED", stats["total_pii"])
    c3.metric("🛡️ VALIDATED SCANS", stats["validated"])
    c4.metric("✓ VALIDATION RATE", f"{stats['rate']:.1f}%")

    # TOP TWO GRAPHS

    show_section(
        "◈ DETECTION ANALYTICS",
        "Visual overview of detected personal information."
    )

    graph_col, donut_col = st.columns([1.25, 1])

    with graph_col:

        with st.container(border=True):

            st.markdown("### 📈 Detection Overview")
            st.caption("PII findings for each completed scan.")

            render_detection_chart(history)

    with donut_col:

        with st.container(border=True):

            st.markdown("### 🍩 PII Category Distribution")
            st.caption("Actual detected category distribution.")

            render_category_donut(counts)

    # THREE INTELLIGENCE CARDS

    show_section(
        "◈ THREAT & PRIVACY INTELLIGENCE",
        "Security status and category-level scan insights."
    )

    threat_col, insight_col, validation_col = st.columns(
        [1, 1, 1],
        gap="medium"
    )

    CARD_HEIGHT = 540

    # THREAT CARD

    with threat_col:

        with st.container(height=CARD_HEIGHT, border=True):

            st.markdown("### ⚠️ Threat Intelligence")

            if stats["total_scans"] == 0:

                st.info("Awaiting first scan.")

            elif stats["failed"] > 0:

                st.warning("Validation review required.")

            else:

                st.success("No validation issues detected.")

            st.metric(
                "Completed Scans",
                stats["total_scans"]
            )

            st.metric(
                "Scans Requiring Review",
                stats["failed"]
            )

            st.divider()

            render_threat_chart(history)

    # PRIVACY INSIGHTS CARD

    with insight_col:

        with st.container(height=CARD_HEIGHT, border=True):

            st.markdown("### 🔐 Privacy Protection Insights")
            st.caption("PII category distribution")

            render_privacy_chart(counts)

            if counts:

                st.metric(
                    "Total PII Findings",
                    sum(counts.values())
                )

            else:

                st.caption(
                    "Demo preview. Complete a scan for actual results."
                )

            st.divider()
            st.caption("PRIVACY ANALYTICS")

    # SECURITY VALIDATION CARD

    with validation_col:

        with st.container(height=CARD_HEIGHT, border=True):

            st.markdown("### 🛡️ Security & Validation")

            render_security_gauge(stats)

            st.metric(
                "Validated Scans",
                f"{stats['validated']} / {stats['total_scans']}"
            )

            st.divider()

            st.markdown("**Application Components**")

            components = [
                "Streamlit Interface",
                "PII Detection Engine",
                "Redaction Pipeline",
                "Output Validation"
            ]

            for component in components:

                st.markdown(
                    f'<span style="color:#42e6b2;">●</span> {component}',
                    unsafe_allow_html=True
                )

    # OPERATIONS CENTER

    show_section("◈ OPERATIONS CENTER")

    activity_col, quick_col = st.columns([1.1, 1])

    with activity_col:

        with st.container(border=True):

            st.markdown("### 🕒 Recent Scan Activity")

            if history:

                recent = list(reversed(history[-6:]))

                activity_df = pd.DataFrame([
                    {
                        "Scan": f"#{item['scan_id']}",
                        "Time": item["timestamp"],
                        "PII Found": item["total_detected"],
                        "Validation": (
                            "PASS" if item["is_valid"] else "REVIEW"
                        )
                    }
                    for item in recent
                ])

                st.dataframe(
                    activity_df,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info(
                    "No recent activity. Complete your first scan."
                )

    with quick_col:

        with st.container(border=True):

            st.markdown("### ⚡ Quick Scan")

            with st.form("quick_scan_form"):

                quick_text = st.text_area(
                    "Text to analyze",
                    placeholder=(
                        "Example: Contact alex@example.com "
                        "or call 9876543210."
                    ),
                    height=125
                )

                quick_submit = st.form_submit_button(
                    "🔍 START SCANNING",
                    use_container_width=True
                )

            if quick_submit:

                if not quick_text.strip():

                    st.warning("Please enter text first.")

                else:

                    try:

                        result = run_scan(quick_text)

                        st.success("Scan completed.")

                        st.markdown("**Protected Output**")

                        st.code(
                            result["redacted_text"],
                            language="text"
                        )

                        st.metric(
                            "PII Detected",
                            result["total_detected"]
                        )

                        st.caption(
                            "Validation: "
                            + (
                                "PASS"
                                if result["is_valid"]
                                else "REVIEW"
                            )
                        )

                    except Exception as error:

                        st.error(f"Scan error: {error}")

    # SCAN PERFORMANCE

    show_section(
        "◈ SCAN PERFORMANCE",
        "Number of PII findings processed in each completed scan."
    )

    with st.container(border=True):

        st.markdown("### ⚡ Scan Performance Analytics")

        if history:

            performance_df = pd.DataFrame([
                {
                    "Scan": f"Scan {item['scan_id']}",
                    "PII Findings": item["total_detected"]
                }
                for item in history[-12:]
            ]).set_index("Scan")

            st.bar_chart(
                performance_df,
                color="#38bdf8",
                height=260
            )

            st.caption(
                "This chart measures findings per scan, not processing time."
            )

        else:

            demo_performance = pd.DataFrame(
                {"PII Findings": [2, 5, 3, 7, 4]},
                index=[
                    "Demo 1",
                    "Demo 2",
                    "Demo 3",
                    "Demo 4",
                    "Demo 5"
                ]
            )

            st.bar_chart(
                demo_performance,
                color="#38bdf8",
                height=260
            )

            st.caption(
                "Illustrative demo preview — not actual scan results."
            )

    show_footer()



# ============================================================
# 13. SMART REDACTION
# ============================================================

elif page == "Smart Redaction":

    show_hero(
        "SMART REDACTION TERMINAL",
        "Detect sensitive information, redact it and validate the output."
    )

    with st.container(border=True):

        st.markdown("### 🔐 Secure Text Analysis")

        st.caption(
            "Use synthetic personal information for testing."
        )

        user_text = st.text_area(
            "Enter text to protect",
            placeholder=(
                "Name: Alex Demo\n"
                "Email: alex@example.com\n"
                "Phone: 9876543210"
            ),
            height=230,
            key="redaction_text"
        )

        scan_button = st.button(
            "🔐 PROTECT MY DATA",
            use_container_width=True
        )

    if scan_button:

        if not user_text.strip():

            st.warning("Please enter text.")

        else:

            try:

                result = run_scan(user_text)

                if result.get("needs_review", False):

                    st.warning(
                        "Redaction completed. Manual review is required."
                    )

                else:

                    st.success(
                        "Redaction and validation completed."
                    )

                # ------------------------------------------------
                # 01. SCAN SUMMARY
                # ------------------------------------------------

                show_section("01 / SCAN SUMMARY")

                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "PII DETECTED",
                    result["total_detected"]
                )

                c2.metric(
                    "VALIDATION",
                    result.get(
                        "review_status",
                        "VALIDATED" if result["is_valid"]
                        else "NEEDS_REVIEW"
                    )
                )

                c3.metric(
                    "NEEDS REVIEW",
                    "YES" if result.get("needs_review", False)
                    else "NO"
                )

                c4.metric(
                    "PROMPT VERSION",
                    result["prompt_version"]
                )

                # ------------------------------------------------
                # 02. PROTECTED OUTPUT
                # ------------------------------------------------

                show_section("02 / PROTECTED OUTPUT")

                with st.container(border=True):

                    st.code(
                        result["redacted_text"],
                        language="text"
                    )

                # ------------------------------------------------
                # 03. DETECTION FINDINGS
                # ------------------------------------------------

                show_section("03 / DETECTION FINDINGS")

                with st.container(border=True):

                    show_findings(result["findings"])

                if result.get("errors"):

                    for error in result["errors"]:
                        st.warning(error)

                # ------------------------------------------------
                # 04. UNCERTAIN MATCH REVIEW
                # ------------------------------------------------

                show_section("04 / UNCERTAIN MATCH REVIEW")

                review_candidates = result.get(
                    "review_candidates", []
                )

                if result.get("needs_review", False):

                    st.warning(
                        "Manual review required. "
                        "The system found information that needs attention."
                    )

                    show_review_candidates(review_candidates)

                    if result.get("review_reason"):

                        st.info(result["review_reason"])

                else:

                    st.success(
                        "No uncertain matches require manual review."
                    )

                if result.get("uncertainty"):

                    st.info(result["uncertainty"])

                # ------------------------------------------------
                # 05. DOWNLOAD REPORTS
                # ------------------------------------------------

                show_section("05 / DOWNLOAD REPORTS")

                c1, c2 = st.columns(2)

                with c1:

                    st.download_button(
                        "⬇️ DOWNLOAD REDACTED TEXT",
                        data=result["redacted_text"],
                        file_name="redacted_output.txt",
                        mime="text/plain",
                        use_container_width=True
                    )

                with c2:

                    st.download_button(
                        "⬇️ DOWNLOAD JSON REPORT",
                        data=json.dumps(
                            safe_json_report(result),
                            indent=2
                        ),
                        file_name="privacy_report.json",
                        mime="application/json",
                        use_container_width=True
                    )

            except Exception as error:

                st.error(
                    f"Unable to process text: {error}"
                )

    show_footer()


# ============================================================
# 14. PII INTELLIGENCE
# ============================================================

elif page == "PII Intelligence":

    show_hero(
        "PII INTELLIGENCE CENTER",
        "Category-level analysis of supported personal information findings."
    )

    history = st.session_state.history
    counts = get_category_counts(history)

    total_findings = sum(counts.values())

    c1, c2, c3 = st.columns(3)

    c1.metric("TOTAL SCANS", len(history))
    c2.metric("TOTAL FINDINGS", total_findings)
    c3.metric("PII CATEGORIES", len(counts))

    show_section("◈ CATEGORY DETECTION ANALYTICS")

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.markdown("### 📊 Category Comparison")

            render_privacy_chart(counts)

    with right:

        with st.container(border=True):

            st.markdown("### 🍩 Category Distribution")

            render_category_donut(counts)

    show_section("◈ SCAN-BY-SCAN ACTIVITY")

    if history:

        activity = pd.DataFrame([
            {
                "Scan": f"Scan {item['scan_id']}",
                "PII Findings": item["total_detected"]
            }
            for item in history
        ])

        st.line_chart(
            activity.set_index("Scan"),
            color="#42e6b2",
            height=300
        )

    else:

        st.info("No scan activity is available yet.")

    show_footer()


# ============================================================
# 15. SECURITY CENTER
# ============================================================

elif page == "Security Center":

    show_hero(
        "CYBERSECURITY CONTROL ROOM",
        "Application security controls and privacy protection information."
    )

    stats = get_statistics()

    c1, c2, c3 = st.columns(3)

    c1.metric("TOTAL SCANS", stats["total_scans"])
    c2.metric("VALIDATED", stats["validated"])
    c3.metric("REQUIRES REVIEW", stats["failed"])

    show_section("◈ APPLICATION COMPONENTS")

    components = [
        (
            "🔍",
            "PII Detection Engine",
            "Processes input text using configured detection rules."
        ),
        (
            "🔒",
            "Redaction Engine",
            "Replaces detected personal information with redaction labels."
        ),
        (
            "✓",
            "Output Validation",
            "Checks the generated output using the engine's validation result."
        ),
        (
            "📊",
            "Analytics Engine",
            "Displays category counts and scan statistics."
        ),
        (
            "🗂️",
            "Audit Metadata",
            "Maintains temporary scan metadata without storing original input text."
        )
    ]

    for icon, name, description in components:

        with st.container(border=True):

            st.markdown(f"### {icon} {name}")

            st.write(description)

            st.success("Application component configured")

    show_section("◈ SECURITY CONFIGURATION")

    with st.container(border=True):

        config = {
            "Application": "Privacy Shield AI",
            "Framework": "Python + Streamlit",
            "Detection": "Configured PII detection engine",
            "Redaction": "Engine-generated protected output",
            "Validation": "Engine validation response",
            "History": "Session-based metadata",
            "Reports": "TXT and JSON export"
        }

        st.json(config)

    st.warning(
        "This is an academic prototype, not a certified security product. "
        "Use synthetic data only. Pattern detection does not establish "
        "identity or document authenticity."
    )

    show_footer()


# ============================================================
# 16. AUDIT VAULT
# ============================================================

elif page == "Audit Vault":

    show_hero(
        "DIGITAL AUDIT VAULT",
        "Review and export privacy-safe scan activity records."
    )

    history = st.session_state.history
    stats = get_statistics()

    c1, c2, c3 = st.columns(3)

    c1.metric("TOTAL SCANS", stats["total_scans"])
    c2.metric("PII FINDINGS", stats["total_pii"])
    c3.metric("VALIDATION RATE", f"{stats['rate']:.1f}%")

    show_section("◈ AUDIT RECORDS")

    if history:

        audit_df = pd.DataFrame([
            {
                "Scan ID": item["scan_id"],
                "Timestamp": item["timestamp"],
                "PII Detected": item["total_detected"],
                "Validation": (
                    "PASS" if item["is_valid"] else "REVIEW"
                ),
                "Prompt Version": item["prompt_version"],
                "Categories": ", ".join(
                    sorted(set(item["categories"]))
                )
            }
            for item in history
        ])

        with st.container(border=True):

            st.dataframe(
                audit_df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "⬇️ EXPORT AUDIT CSV",
                data=audit_df.to_csv(index=False),
                file_name="privacy_audit.csv",
                mime="text/csv",
                use_container_width=True
            )

        show_section("◈ AUDIT ACTIONS")

        if st.button(
            "🗑️ CLEAR SESSION AUDIT HISTORY",
            use_container_width=True
        ):

            st.session_state.history = []
            st.session_state.last_result = None
            st.session_state.scan_counter = 0

            st.rerun()

    else:

        with st.container(border=True):

            st.info(
                "No audit records are available. "
                "Complete a scan to create the first record."
            )

            st.markdown("""
            <div style="text-align:center;padding:25px;">
                <div style="font-size:45px;">🗂️</div>
                <div style="color:#55eaff;font-weight:900;">
                    AUDIT VAULT READY
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.caption(
        "Audit history is session-based. "
        "It is not permanent database storage."
    )

    show_footer()
