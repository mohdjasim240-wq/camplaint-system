from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from .nlp_pipeline import analyze_complaint
from .db import init_db, insert_complaint, get_complaints, resolve_complaint, get_connection


app = FastAPI(title="College Complaint System")

# Allow frontend (file:// or localhost) to access backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # in real life, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ComplaintRequest(BaseModel):
    name: str
    usn: str
    branch: str
    text: str

@app.on_event("startup")
def startup_event():
    init_db()

@app.post("/submit")
def submit_complaint(payload: ComplaintRequest):
    analysis = analyze_complaint(payload.text)

    new_id = insert_complaint(
        student_name=payload.name,
        usn=payload.usn,
        branch=payload.branch,
        text=payload.text,
        is_spam=analysis["is_spam"],
        category=analysis["category"],
        sentiment=analysis["sentiment"],
        is_toxic=analysis["is_toxic"],
        is_critical=analysis["is_critical"]
    )

    return {
        "message": "Complaint submitted successfully",
        "id": new_id,
        "student": {
            "name": payload.name,
            "usn": payload.usn,
            "branch": payload.branch,
        },
        "analysis": analysis
    }

@app.get("/admin/complaints")
def admin_get_complaints(
    show_spam: bool = True,
    only_critical: bool = False,
    category: Optional[str] = None,
    status: Optional[str] = "PENDING"
):
    data = get_complaints(
        show_spam=show_spam,
        only_critical=only_critical,
        category=category,
        status=status
    )
    return {"complaints": data}

@app.post("/admin/complaints/{complaint_id}/resolve")
def resolve_complaint_endpoint(complaint_id: int):
    message = "Your complaint has been looked into and action has been taken."

    resolve_complaint(
        complaint_id=complaint_id,
        admin_message=message
    )

    return {
        "message": "Complaint marked as resolved",
        "student_message": message
    }


#@app.delete("/admin/complaints/{complaint_id}")
#def admin_delete_complaint(complaint_id: int):
 #   deleted = delete_complaint(complaint_id)
  #  if not deleted:
   #     raise HTTPException(status_code=404, detail="Complaint not found")
    #return {"message": "Complaint deleted"}

@app.get("/complaints/{complaint_id}/status")
def get_complaint_status(complaint_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT status, admin_message
        FROM complaints
        WHERE id = ?
        """,
        (complaint_id,)
    )

    row = cur.fetchone()
    conn.close()

    if not row:
        return {"error": "Complaint not found"}

    return {
        "status": row[0],
        "admin_message": row[1]
    }
