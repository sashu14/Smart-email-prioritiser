import streamlit as st
import pandas as pd
from gmail_utils import get_gmail_service, fetch_latest_emails
from ai_utils import score_email
import os
from dotenv import load_dotenv

load_dotenv()

# Page Config
st.set_page_config(
    page_title="Smart Email Prioritizer",
    page_icon="📧",
    layout="wide"
)

# Custom CSS for Premium Look
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
        color: #ffffff;
    }
    .stButton>button {
        width: 100%;
        border-radius: 10px;
        background: linear-gradient(45deg, #FF4B2B, #FF416C);
        color: white;
        border: none;
        padding: 10px 20px;
        font-weight: bold;
    }
    .email-card {
        background: rgba(255, 255, 255, 0.05);
        padding: 20px;
        border-radius: 15px;
        border-left: 5px solid #FF4B2B;
        margin-bottom: 15px;
        transition: transform 0.3s;
    }
    .email-card:hover {
        transform: scale(1.02);
        background: rgba(255, 255, 255, 0.08);
    }
    .priority-badge {
        background: #FF4B2B;
        padding: 4px 10px;
        border-radius: 5px;
        font-size: 0.8rem;
        font-weight: bold;
    }
    .header-text {
        color: #FF4B2B;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("🛡️ Secure Access")
    st.markdown("Use the button below to authenticate with your Google Account.")
    
    st.info("💡 Tip: This app uses Google OAuth to securely fetch your emails. No passwords needed!")
    
    st.markdown("---")
    st.markdown("### 🧠 AI Engine")
    custom_hf_token = st.text_input("HF API Token (Optional)", type="password", help="Provide your own token if the default one hits rate limits.", key="hf_token_custom")

# Main UI
st.title("📧 Smart Email Prioritizer")
st.markdown("#### The simplest way to focus on what matters.")

if st.button("🚀 Prioritize My Inbox", key="prioritize_btn"):
    hf_token = custom_hf_token if custom_hf_token else os.getenv("HUGGINGFACE_TOKEN")
    
    if not hf_token:
        st.error("AI Engine Token missing. Please check your .env file or provide a custom token in the sidebar.")
    else:
        with st.spinner("Authenticating and scoring priorities..."):
            try:
                service = get_gmail_service()
                if not service:
                    st.error("Failed to connect to Gmail. Ensure `credentials.json` is present and you are a test user.")
                else:
                    # Fetching up to 100 emails
                    emails = fetch_latest_emails(service, max_results=100)
                    
                    if not emails:
                        st.info("No unread emails found in your inbox.")
                    else:
                        prioritized_emails = []
                        # Create a progress bar for analysis
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        for i, mail in enumerate(emails):
                            status_text.text(f"Analyzing email {i+1}/{len(emails)}...")
                            analysis = score_email(mail['subject'], mail['snippet'], token=hf_token)
                            mail['priority_score'] = analysis['score']
                            mail['top_labels'] = analysis['labels']
                            prioritized_emails.append(mail)
                            progress_bar.progress((i + 1) / len(emails))
                        
                        status_text.empty()
                        progress_bar.empty()
                        
                        # Sort by Priority Score
                        prioritized_emails.sort(key=lambda x: x['priority_score'], reverse=True)
                        
                        st.success(f"Analyzed {len(prioritized_emails)} emails. Here are your top 5 priorities:")
                        
                        # Display Top 5
                        for mail in prioritized_emails[:5]:
                            with st.container():
                                st.markdown(f"""
                                <div class="email-card">
                                    <span class="priority-badge">Priority: {mail['priority_score']}/100</span>
                                    <h3 style="margin-top: 10px;">{mail['subject']}</h3>
                                    <p><strong>From:</strong> {mail['sender']}</p>
                                    <p style="color: #ccc;">{mail['snippet']}...</p>
                                    <p><small>Labels: {', '.join(mail['top_labels'])}</small></p>
                                </div>
                                """, unsafe_allow_html=True)
                                
            except Exception as e:
                st.error(f"Error: {e}")

# Footer removed as requested
