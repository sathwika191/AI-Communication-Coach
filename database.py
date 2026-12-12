
import sqlite3
import pandas as pd


DB_NAME = "communication_coach.db"


def create_table():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            date TEXT DEFAULT CURRENT_TIMESTAMP,

            mode TEXT,

            question TEXT,

            answer TEXT,

            clarity REAL,

            structure REAL,

            grammar REAL,

            conciseness REAL,

            answer_quality REAL,

            feedback TEXT

        )
    """)

    conn.commit()
    conn.close()


def save_session(mode, question, answer, evaluation):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO sessions (
            mode,
            question,
            answer,
            clarity,
            structure,
            grammar,
            conciseness,
            answer_quality,
            feedback
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        mode,
        question,
        answer,
        evaluation["clarity"],
        evaluation["structure"],
        evaluation["grammar"],
        evaluation["conciseness"],
        evaluation["answer_quality"],
        evaluation["feedback"]
    ))

    conn.commit()
    conn.close()


def get_sessions():

    conn = sqlite3.connect(DB_NAME)

    df = pd.read_sql_query(
        "SELECT * FROM sessions ORDER BY id DESC",
        conn
    )

    conn.close()

    return df


def get_average_scores():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            AVG(clarity),
            AVG(structure),
            AVG(grammar),
            AVG(conciseness),
            AVG(answer_quality)
        FROM (
            SELECT *
            FROM sessions
            ORDER BY id DESC
            LIMIT 5
        )
    """)

    result = cursor.fetchone()

    conn.close()

    skills = [
        "clarity",
        "structure",
        "grammar",
        "conciseness",
        "answer_quality"
    ]

    return dict(zip(skills, result))


def get_weakest_skill():

    scores = get_average_scores()

    valid_scores = {
        skill: score
        for skill, score in scores.items()
        if score is not None
    }

    if not valid_scores:
        return None

    return min(valid_scores, key=valid_scores.get)
