import streamlit as st
from detector import PhishingDetector
from config import AVAILABLE_MODELS, DEFAULT_MODEL

st.set_page_config(
    page_title="Phishing Email Detector",
    page_icon="🛡️",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    /* Main container padding */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }

    /* Header styling */
    .main-header {
        text-align: center;
        padding: 1rem 0 2rem 0;
        border-bottom: 1px solid #e0e0e0;
        margin-bottom: 2rem;
    }

    /* Result card styling */
    .result-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        color: white;
        margin-bottom: 1.5rem;
    }

    .result-card.phishing {
        background: linear-gradient(135deg, #ff416c 0%, #ff4b2b 100%);
    }

    .result-card.suspicious {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    }

    .result-card.legitimate {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
    }

    .result-classification {
        font-size: 2rem;
        font-weight: bold;
        margin-bottom: 0.5rem;
    }

    .result-confidence {
        font-size: 1.2rem;
        opacity: 0.9;
    }

    /* Section headers */
    .section-header {
        font-size: 0.9rem;
        font-weight: 600;
        color: #666;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 0.5rem;
    }

    /* Indicator item */
    .indicator-item {
        background: #f8f9fa;
        border-left: 4px solid #ff4b2b;
        padding: 0.75rem 1rem;
        margin-bottom: 0.5rem;
        border-radius: 0 8px 8px 0;
    }

    .indicator-type {
        font-weight: 600;
        color: #333;
        margin-bottom: 0.25rem;
    }

    .indicator-detail {
        color: #666;
        font-size: 0.9rem;
    }

    /* Empty state */
    .empty-state {
        text-align: center;
        padding: 3rem 2rem;
        color: #999;
    }

    .empty-state-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>🛡️ Phishing Email Detector</h1>
    <p style="color: #666; margin: 0;">Analyze emails for phishing attempts using AI</p>
</div>
""", unsafe_allow_html=True)

# Initialize session state
if "result" not in st.session_state:
    st.session_state.result = None
if "analyzing" not in st.session_state:
    st.session_state.analyzing = False

# Two-column layout
col_input, col_output = st.columns([45, 55], gap="large")

# LEFT COLUMN - Input
with col_input:
    st.markdown('<p class="section-header">📝 Input</p>', unsafe_allow_html=True)

    # Model selection
    selected_model = st.selectbox(
        "Model",
        options=list(AVAILABLE_MODELS.keys()),
        index=list(AVAILABLE_MODELS.keys()).index(DEFAULT_MODEL),
        format_func=lambda x: AVAILABLE_MODELS[x],
        label_visibility="collapsed"
    )

    st.markdown('<p class="section-header" style="margin-top: 1rem;">Email Content</p>', unsafe_allow_html=True)

    # Email input
    email_input = st.text_area(
        "Email Content",
        height=400,
        placeholder="Paste the email content here...\n\nYou can paste:\n• Full email with headers (From, To, Subject)\n• Just the email body\n• Multiple emails",
        label_visibility="collapsed"
    )

    # Analyze button
    analyze_clicked = st.button("🔍 ANALYZE", type="primary", use_container_width=True)

# RIGHT COLUMN - Output
with col_output:
    st.markdown('<p class="section-header">📊 Analysis Result</p>', unsafe_allow_html=True)

    # Handle analysis
    if analyze_clicked:
        if not email_input.strip():
            st.error("Please paste some email content to analyze.")
        else:
            with st.spinner(""):
                # Show loading state
                loading_placeholder = st.empty()
                loading_placeholder.markdown("""
                <div style="text-align: center; padding: 3rem;">
                    <div style="font-size: 2rem; margin-bottom: 1rem;">🔄</div>
                    <p style="color: #666;">Analyzing email...</p>
                </div>
                """, unsafe_allow_html=True)

                # Perform analysis
                detector = PhishingDetector(model=selected_model)
                st.session_state.result = detector.analyze(email_input)

                # Clear loading
                loading_placeholder.empty()

    # Display result
    result = st.session_state.result

    if result is None:
        # Empty state
        st.markdown("""
        <div class="empty-state">
            <div class="empty-state-icon">📧</div>
            <p>Paste an email and click <strong>Analyze</strong><br>to check for phishing attempts</p>
        </div>
        """, unsafe_allow_html=True)

    elif result.get("error") and not result.get("classification"):
        # Error state
        st.error(result["error"])

    else:
        # Result display
        classification = result.get("classification", "UNKNOWN")
        confidence = result.get("confidence", 0)
        risk_level = result.get("risk_level", "UNKNOWN")

        # Classification emoji and card class
        emoji_map = {"PHISHING": "🚨", "SUSPICIOUS": "⚠️", "LEGITIMATE": "✅"}
        class_map = {"PHISHING": "phishing", "SUSPICIOUS": "suspicious", "LEGITIMATE": "legitimate"}

        emoji = emoji_map.get(classification, "❓")
        card_class = class_map.get(classification, "")

        # Result card
        st.markdown(f"""
        <div class="result-card {card_class}">
            <div class="result-classification">{emoji} {classification}</div>
            <div class="result-confidence">{confidence}% Confidence • {risk_level} Risk</div>
        </div>
        """, unsafe_allow_html=True)

        # Summary
        summary = result.get("summary", "")
        if summary:
            st.markdown('<p class="section-header">Summary</p>', unsafe_allow_html=True)
            st.markdown(f"<p style='color: #444; line-height: 1.6;'>{summary}</p>", unsafe_allow_html=True)

        # Risk Indicators (only for PHISHING or SUSPICIOUS)
        indicators = result.get("indicators", [])
        if indicators and classification in ["PHISHING", "SUSPICIOUS"]:
            st.markdown('<p class="section-header" style="margin-top: 1.5rem;">Risk Indicators</p>', unsafe_allow_html=True)

            for indicator in indicators:
                ind_type = indicator.get("type", "Unknown")
                ind_detail = indicator.get("detail", "")

                st.markdown(f"""
                <div class="indicator-item">
                    <div class="indicator-type">🔸 {ind_type}</div>
                    <div class="indicator-detail">{ind_detail}</div>
                </div>
                """, unsafe_allow_html=True)


if __name__ == "__main__":
    from streamlit import runtime
    if not runtime.exists():
        import subprocess
        import sys
        subprocess.run([sys.executable, "-m", "streamlit", "run", __file__])
    else:
        pass  # Already running inside Streamlit — UI code above handles everything
