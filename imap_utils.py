import imaplib
import email
from email.header import decode_header
import html2text

def clean_text(text):
    h = html2text.HTML2Text()
    h.ignore_links = True
    return h.handle(text).strip()

def fetch_emails_imap(user_email, password, max_results=100):
    """
    Fetches emails using IMAP (Email/App Password).
    """
    try:
        # Connect to Gmail IMAP
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(user_email, password)
        mail.select("inbox")

        # Search for all unread emails or just the latest ones
        # We fetch the latest max_results
        status, messages = mail.search(None, 'ALL')
        if status != 'OK':
            return []

        email_ids = messages[0].split()
        # Get the latest ones
        latest_ids = email_ids[-max_results:]
        latest_ids.reverse()

        emails = []
        for e_id in latest_ids:
            res, msg_data = mail.fetch(e_id, '(RFC822)')
            if res != 'OK':
                continue

            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    
                    # Decode Subject
                    subject, encoding = decode_header(msg["Subject"])[0]
                    if isinstance(subject, bytes):
                        subject = subject.decode(encoding if encoding else "utf-8", errors="ignore")
                    
                    # Sender
                    sender = msg.get("From")
                    
                    # Extract Snippet (Body)
                    snippet = ""
                    if msg.is_multipart():
                        for part in msg.walk():
                            content_type = part.get_content_type()
                            content_disposition = str(part.get("Content-Disposition"))
                            if content_type == "text/plain" and "attachment" not in content_disposition:
                                snippet = part.get_payload(decode=True).decode(errors="ignore")
                                break
                    else:
                        snippet = msg.get_payload(decode=True).decode(errors="ignore")
                    
                    # Clean the snippet to ~200 chars
                    snippet = clean_text(snippet)[:200]
                    
                    emails.append({
                        'id': e_id.decode(),
                        'subject': subject,
                        'sender': sender,
                        'snippet': snippet,
                        'date': msg.get("Date")
                    })
        
        mail.close()
        mail.logout()
        return emails

    except imaplib.IMAP4.error as e:
        raise Exception(f"Login failed: {e}")
    except Exception as e:
        raise Exception(f"Error fetching emails: {e}")
