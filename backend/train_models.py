from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib
import os

# Synthetic dataset (you can expand this later)
texts = [
    # Hostel issues
    "No water in hostel bathroom since morning",
    "Hostel food is very bad and unhealthy",
    "Electricity problem in hostel rooms at night",
    "Hostel security guards are rude",
    # Academic
    "Teacher not completing syllabus on time",
    "Difficult to understand lectures in data structures class",
    "Exam timetable is very confusing",
    "Need extra lab sessions for programming",
    # Cleanliness
    "Classroom is very dirty and not cleaned",
    "Toilets are not cleaned regularly",
    "There is a bad smell near canteen area",
    # Technical
    "College wifi is not working properly",
    "Online portal is very slow",
    "Unable to login to student portal",
    # Other genuine complaints
    "Library is too crowded during exams",
    "Bus timing is not proper",
    # Spam / nonsense
    "Win free iPhone click this link now",
    "You are selected for lottery claim money now",
    "This is just a test message lol",
    "asdfghjkl qwerty random text",
    "Free movie tickets click here now"
]

is_spam = [
    0, 0, 0, 0,   # hostel
    0, 0, 0, 0,   # academic
    0, 0, 0,      # cleanliness
    0, 0, 0,      # technical
    0, 0,         # other legit
    1, 1, 1, 1, 1 # spam
]

categories = [
    "hostel", "hostel", "hostel", "hostel",
    "academic", "academic", "academic", "academic",
    "cleanliness", "cleanliness", "cleanliness",
    "technical", "technical", "technical",
    "other", "other",
    "other", "other", "other", "other", "other"
]

def train_and_save_models():
    # Spam classifier
    X_train, X_test, y_train, y_test = train_test_split(
        texts, is_spam, test_size=0.2, random_state=42
    )

    spam_clf = Pipeline([
        ("tfidf", TfidfVectorizer()),
        ("svm", LinearSVC())
    ])

    spam_clf.fit(X_train, y_train)
    y_pred = spam_clf.predict(X_test)
    print("=== Spam Classifier Report ===")
    print(classification_report(y_test, y_pred))

    # Category classifier (only on non-spam data)
    non_spam_texts = [t for t, s in zip(texts, is_spam) if s == 0]
    non_spam_cats = [c for c, s in zip(categories, is_spam) if s == 0]

    Xc_train, Xc_test, yc_train, yc_test = train_test_split(
        non_spam_texts, non_spam_cats, test_size=0.2, random_state=42
    )

    cat_clf = Pipeline([
        ("tfidf", TfidfVectorizer()),
        ("svm", LinearSVC())
    ])

    cat_clf.fit(Xc_train, yc_train)
    ycp = cat_clf.predict(Xc_test)
    print("=== Category Classifier Report ===")
    print(classification_report(yc_test, ycp))

    # Save models
    models_dir = os.path.join(os.path.dirname(__file__), "models")
    os.makedirs(models_dir, exist_ok=True)

    joblib.dump(spam_clf, os.path.join(models_dir, "spam_clf.pkl"))
    joblib.dump(cat_clf, os.path.join(models_dir, "category_clf.pkl"))
    print("Models saved to backend/models/")

if __name__ == "__main__":
    train_and_save_models()
