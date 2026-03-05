# 📧 Smart Email Prioritizer

[![Live Demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://smart-email-prioritiser-xdcmzfoxp7xdcaujrzuhvi.streamlit.app)

Never miss an urgent email again. This tool reads your Gmail inbox, scores emails by urgency and importance using AI, and shows you the top 5 messages you should read first.

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.8+
- A HuggingFace API Token (Free).
- A Google **App Password** (See below).

### 2. Setup Google App Password
For security, this app uses an App Password instead of your primary password:
1. Go to your [Google Account](https://myaccount.google.com/).
2. Select **Security**.
3. Under 'Signing in to Google', select **2-Step Verification** (enable it if not done).
4. Scroll to the bottom and select **App passwords**.
5. Select **Mail** and your device, then click **Generate**.
6. Copy the 16-character code.

### 3. Installation
```bash
pip install -r requirements.txt
```

### 4. Running the App
```bash
streamlit run app.py
```

## 🧠 How it Works
1. **Secure Login**: Enter your Gmail ID and the 16-character App Password.
2. **IMAP Fetching**: Securely fetches the latest 100 emails directly.
3. **HuggingFace AI**: Uses Zero-Shot Classification (`facebook/bart-large-mnli`) to score each email.
4. **Dashboard**: Displays your top 5 high-priority emails with urgency scores.

## 🛡️ Privacy
The app connects directly to Google's IMAP servers. Your credentials are never stored permanently—they only last for the current session in the app.
