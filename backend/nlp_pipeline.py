import os
import joblib

# Simple keyword-based sentiment & toxicity detection

NEGATIVE_WORDS = [
    "bad", "worst", "terrible", "ugly", "rude", "dirty",
    "smell", "problem", "issue", "not working", "no water",
    "unhealthy", "slow", "crowded", "confusing"
]

POSITIVE_WORDS = [
    "good", "nice", "great", "excellent", "improved"
]

TOXIC_WORDS = [
    "stupid", "idiot", "nonsense", "bloody", "useless",
    "shut up", "hate", "madarchod", "bhenchod", "fuck"
]

CRITICAL_WORDS = [
    "urgent", "immediately", "emergency", "no water",
    "electricity problem", "harassment", "fight", "unsafe",
    "security", "injury"
]

BASE_DIR = os.path.dirname(__file__)
MODELS_DIR = os.path.join(BASE_DIR, "models")

# Load the models we just trained
spam_clf = joblib.load(os.path.join(MODELS_DIR, "spam_clf.pkl"))
category_clf = joblib.load(os.path.join(MODELS_DIR, "category_clf.pkl"))

def simple_sentiment(text: str) -> str:
    t = text.lower()
    score = 0
    for w in POSITIVE_WORDS:
        if w in t:
            score += 1
    for w in NEGATIVE_WORDS:
        if w in t:
            score -= 1
    if score > 0:
        return "positive"
    elif score < 0:
        return "negative"
    else:
        return "neutral"

def is_toxic(text: str) -> bool:
    t = text.lower()
    return any(word in t for word in TOXIC_WORDS)

def is_critical(text: str) -> bool:
    t = text.lower()
    if any(word in t for word in CRITICAL_WORDS):
        return True
    if ("no water" in t or "no electricity" in t) and "hostel" in t:
        return True
    return False

def analyze_complaint(text: str) -> dict:
    # 1. Spam detection
    spam_pred = spam_clf.predict([text])[0]
    is_spam = bool(spam_pred)

    # 2. Category (only if not spam)
    if not is_spam:
        category = category_clf.predict([text])[0]
    else:
        category = "spam"

    # 3. Sentiment
    sentiment = simple_sentiment(text)

    # 4. Toxicity
    toxic = is_toxic(text)

    # 5. Critical
    critical = is_critical(text)

    return {
        "is_spam": is_spam,
        "category": category,
        "sentiment": sentiment,
        "is_toxic": toxic,
        "is_critical": critical,
    }
