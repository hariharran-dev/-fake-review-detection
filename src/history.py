import sqlite3
from contextlib import contextmanager, closing

from flask import current_app, request


@contextmanager
def database():
    with closing(sqlite3.connect(current_app.config["HISTORY_DB"])) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP,
            text TEXT, label TEXT, score REAL, source TEXT)""")
        yield db


def save(rows, source):
    if request.headers.get("X-Save-History") != "yes":
        return
    with database() as db:
        db.executemany("INSERT INTO reviews(text,label,score,source) VALUES(?,?,?,?)",
                       [(r["text"], r["label"], r["fake_score"], source) for r in rows])


def history():
    with database() as db:
        if request.method == "DELETE":
            db.execute("DELETE FROM reviews")
            return {"cleared": True}
        page = max(1, min(request.args.get("page", 1, type=int), 100000000))
        counts = dict.fromkeys(["fake", "real", "unknown"], 0)
        counts.update(db.execute("SELECT label,count(*) FROM reviews GROUP BY label"))
        rows = db.execute("""SELECT created, text, label, score AS fake_score, source
                             FROM reviews ORDER BY id DESC LIMIT 10 OFFSET ?""",
                          ((page - 1) * 10,))
        return {"rows": [dict(r) for r in rows], "counts": counts, "page": page}
