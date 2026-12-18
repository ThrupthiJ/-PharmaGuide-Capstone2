import sqlite3
from pathlib import Path
from .config import settings
def db():
    Path(settings.DATABASE_PATH).parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(settings.DATABASE_PATH); c.row_factory=sqlite3.Row; return c
def init_db():
    with db() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS chats(id INTEGER PRIMARY KEY, session TEXT, question TEXT, answer TEXT, sources TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS feedback(id INTEGER PRIMARY KEY, session TEXT, rating INTEGER, comment TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS approvals(id INTEGER PRIMARY KEY, session TEXT, summary TEXT, status TEXT DEFAULT 'pending', created TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS evaluations(id INTEGER PRIMARY KEY, question TEXT, score REAL, passed INTEGER, created TEXT DEFAULT CURRENT_TIMESTAMP);
        ''')
def save_chat(session,q,a,s):
    import json
    with db() as c: c.execute("INSERT INTO chats(session,question,answer,sources) VALUES(?,?,?,?)",(session,q,a,json.dumps(s)))
def history(session):
    with db() as c: return [dict(x) for x in c.execute("SELECT * FROM chats WHERE session=? ORDER BY id",(session,))]
