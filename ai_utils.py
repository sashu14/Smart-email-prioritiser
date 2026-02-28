import requests
import os
from dotenv import load_dotenv

load_dotenv()

# We use the HuggingFace Inference API for zero-shot classification
# This is free and doesn't require downloading large models locally.
API_URL = "https://api-inference.huggingface.co/models/facebook/bart-large-mnli"

def get_huggingface_headers(token=None):
    if not token:
        token = os.getenv("HUGGINGFACE_TOKEN")
    return {"Authorization": f"Bearer {token}"}

def score_email(subject, snippet, token=None):
    """
    Scores an email based on urgency and importance using zero-shot classification.
    """
    headers = get_huggingface_headers(token)
    text = f"Subject: {subject}\nContent: {snippet}"
    
    # Define labels for classification
    candidate_labels = ["urgent", "important", "casual", "spam", "work related", "personal"]
    
    payload = {
        "inputs": text,
        "parameters": {"candidate_labels": candidate_labels}
    }
    
    try:
        response = requests.post(API_URL, headers=headers, json=payload)
        output = response.json()
        
        # If the API returns an error (e.g., model loading), we handle it
        if "error" in output:
            print(f"HF API Error: {output['error']}")
            return {"score": 0, "labels": ["error"]}

        # Extract scores
        labels = output.get("labels", [])
        scores = output.get("scores", [])
        
        score_dict = dict(zip(labels, scores))
        
        # Calculate a priority score (0-100)
        # Weighted sum of urgent and important
        priority_score = (score_dict.get("urgent", 0) * 0.6 + score_dict.get("important", 0) * 0.4) * 100
        
        # Boost if it's work related
        if score_dict.get("work related", 0) > 0.5:
            priority_score += 10
            
        # Penalize if it's spam or casual
        if score_dict.get("spam", 0) > 0.5:
            priority_score = priority_score * 0.1
        elif score_dict.get("casual", 0) > 0.6:
            priority_score = priority_score * 0.5
            
        return {
            "score": round(min(priority_score, 100), 2),
            "labels": labels[:3] # Top 3 labels
        }
    except Exception as e:
        print(f"Error in scoring email: {e}")
        return {"score": 0, "labels": ["error"]}
