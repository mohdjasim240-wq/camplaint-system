import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime
from typing import List, Dict, Any, Optional
import os

# Firebase initialization
if not firebase_admin._apps:
    cred = credentials.Certificate(
        os.path.join(os.path.dirname(__file__), "serviceAccountKey.json")
    )
    firebase_admin.initialize_app(cred)

db = firestore.client()
complaints_ref = db.collection("complaints")


def init_db():
    # Firestore doesn't need initialization
    pass


def insert_complaint(
    student_name: str,
    usn: str,
    branch: str,
    text: str,
    is_spam: bool,
    category: str,
    sentiment: str,
    is_toxic: bool,
    is_critical: bool
) -> str:

    doc = {
        "student_name": student_name,
        "usn": usn,
        "branch": branch,
        "text": text,
        "is_spam": is_spam,
        "category": category,
        "sentiment": sentiment,
        "is_toxic": is_toxic,
        "is_critical": is_critical,
        "status": "PENDING",
        "admin_message": None,
        "created_at": datetime.utcnow()
    }

    result = complaints_ref.add(doc)
    return result[1].id


def get_complaints(
    show_spam: bool = True,
    only_critical: bool = False,
    category: Optional[str] = None,
    status: Optional[str] = "PENDING"
) -> List[Dict[str, Any]]:

    query = complaints_ref

    if status:
        query = query.where("status", "==", status)

    if not show_spam:
        query = query.where("is_spam", "==", False)

    if only_critical:
        query = query.where("is_critical", "==", True)

    if category and category.lower() != "all":
        query = query.where("category", "==", category)

    docs = query.order_by(
        "created_at",
        direction=firestore.Query.DESCENDING
    ).stream()

    results = []
    for doc in docs:
        data = doc.to_dict()
        data["id"] = doc.id
        results.append(data)

    return results


def resolve_complaint(complaint_id: str, admin_message: str):
    complaints_ref.document(complaint_id).update({
        "status": "RESOLVED",
        "admin_message": admin_message
    })


def get_complaint_status(complaint_id: str):
    doc = complaints_ref.document(complaint_id).get()
    if not doc.exists:
        return None
    return doc.to_dict()
