import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Any, Optional

DB_PATH = os.path.join(os.path.dirname(__file__), "complaints.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
       """
CREATE TABLE IF NOT EXISTS complaints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT NOT NULL,
    usn TEXT NOT NULL,
    branch TEXT NOT NULL,
    text TEXT NOT NULL,
    is_spam INTEGER NOT NULL,
    category TEXT NOT NULL,
    sentiment TEXT NOT NULL,
    is_toxic INTEGER NOT NULL,
    is_critical INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'PENDING',
    admin_message TEXT,
    created_at TEXT NOT NULL
)
"""
    )
    conn.commit()
    conn.close()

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
) -> int:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO complaints (
            student_name,
            usn,
            branch,
            text,
            is_spam,
            category,
            sentiment,
            is_toxic,
            is_critical,
            status,
            admin_message,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            student_name,
            usn,
            branch,
            text,
            int(is_spam),
            category,
            sentiment,
            int(is_toxic),
            int(is_critical),
            "PENDING",          # 👈 NEW
            None,               # 👈 NEW
            datetime.utcnow().isoformat()
        )
    )

    complaint_id = cur.lastrowid
    conn.commit()
    conn.close()
    return complaint_id

def get_complaints(
    show_spam: bool = True,
    only_critical: bool = False,
    category: Optional[str] = None,
    status: Optional[str] = "PENDING"
) -> List[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()

    query = "SELECT * FROM complaints WHERE 1=1"
    params = []
   
   
    if status:
        query += " AND status = ?"
        params.append(status)


    if not show_spam:
        query += " AND is_spam = 0"

    if only_critical:
        query += " AND is_critical = 1"

    if category and category.lower() != "all":
        query += " AND category = ?"
        params.append(category)

    query += " ORDER BY datetime(created_at) DESC"

    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()

    return [dict(row) for row in rows]

def delete_complaint(complaint_id: int) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM complaints WHERE id = ?", (complaint_id,))
    conn.commit()
    deleted = cur.rowcount > 0
    conn.close()
    return deleted

def resolve_complaint(complaint_id: int, admin_message: str):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        UPDATE complaints
        SET status = ?, admin_message = ?
        WHERE id = ?
        """,
        ("RESOLVED", admin_message, complaint_id)
    )

    conn.commit()
    conn.close()
