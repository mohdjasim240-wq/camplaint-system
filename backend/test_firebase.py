import firebase_admin
from firebase_admin import credentials, firestore
import os

cred = credentials.Certificate(
    os.path.join(os.path.dirname(__file__), "serviceAccountKey.json")
)
firebase_admin.initialize_app(cred)

db = firestore.client()
db.collection("test").add({"message": "firebase connected"})

print("Firebase connected successfully")
