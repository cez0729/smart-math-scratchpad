import sqlite3
import json
from datetime import datetime


DB_PATH = "smart_math_sessions.db"


def init_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mode TEXT NOT NULL,
            problem_title TEXT,
            solution_text TEXT,
            analysis_json TEXT,
            report_text TEXT,
            score REAL,
            created_at TEXT NOT NULL
        )
        """
    )

    conn.commit()
    conn.close()


def save_session(
    mode: str,
    problem_title: str,
    solution_text: str,
    analysis: dict,
    report_text: str
) -> int:
    init_database()

    score = analysis.get("summary", {}).get("score", 0)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO sessions (
            mode,
            problem_title,
            solution_text,
            analysis_json,
            report_text,
            score,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            mode,
            problem_title,
            solution_text,
            json.dumps(analysis),
            report_text,
            score,
            created_at
        )
    )

    session_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return session_id


def get_all_sessions() -> list[dict]:
    init_database()

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, mode, problem_title, score, created_at
        FROM sessions
        ORDER BY id DESC
        """
    )

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_session(session_id: int) -> dict | None:
    init_database()

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM sessions
        WHERE id = ?
        """,
        (session_id,)
    )

    row = cursor.fetchone()
    conn.close()

    if row is None:
        return None

    data = dict(row)
    data["analysis"] = json.loads(data["analysis_json"])

    return data


def delete_session(session_id: int):
    init_database()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM sessions
        WHERE id = ?
        """,
        (session_id,)
    )

    conn.commit()
    conn.close()


def delete_all_sessions():
    init_database()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM sessions")

    conn.commit()
    conn.close()