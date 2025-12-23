from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from contextlib import asynccontextmanager

from .nlp_pipeline import analyze_complaint
from .db import (
    init_db,
    insert_complaint,
    get_complaints,
    resolve_complaint,
    get_complaint_status
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(
    title="College Complaint System",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ComplaintRequest(BaseModel):
    name: str
    usn: str
    branch: str
    text: str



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
        "analysis": analysis
    }


@app.get("/admin/complaints")
def admin_get_complaints(
    show_spam: bool = True,
    only_critical: bool = False,
    category: Optional[str] = None,
    status: Optional[str] = "PENDING"
):
    return {
        "complaints": get_complaints(
            show_spam=show_spam,
            only_critical=only_critical,
            category=category,
            status=status
        )
    }


@app.post("/admin/complaints/{complaint_id}/resolve")
def resolve_complaint_endpoint(complaint_id: str):
    message = "Your complaint has been looked into and action has been taken."

    resolve_complaint(
        complaint_id=complaint_id,
        admin_message=message
    )

    return {
        "message": "Complaint marked as resolved",
        "student_message": message
    }


@app.get("/complaints/{complaint_id}/status")
def get_status(complaint_id: str):
    data = get_complaint_status(complaint_id)
    if not data:
        return {"error": "Complaint not found"}

    return {
        "status": data["status"],
        "admin_message": data["admin_message"]
    }
