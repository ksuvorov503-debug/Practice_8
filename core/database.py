import sqlite3
from typing import Dict, Any, Optional

DB_FILE = "quests.db"

class Database:
    def __init__(self):
        self.conn = sqlite3.connect(DB_FILE)
        self._create_tables()

    def _create_tables(self):
        c = self.conn.cursor()
        c.execute("""
        CREATE TABLE IF NOT EXISTS quests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT UNIQUE NOT NULL,
            difficulty TEXT CHECK(difficulty IN ('Легкий','Средний','Сложный','Эпический')),
            reward INTEGER,
            description TEXT,
            deadline TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        c.execute("""
        CREATE TABLE IF NOT EXISTS quest_versions (
            id INTEGER PRIMARY KEY,
            quest_id INTEGER,
            title TEXT,
            difficulty TEXT,
            reward INTEGER,
            description TEXT,
            created_at TIMESTAMP,
            FOREIGN KEY (quest_id) REFERENCES quests(id)
        )
        """)
        c.execute("""
        CREATE TABLE IF NOT EXISTS locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quest_id INTEGER,
            x REAL,
            y REAL,
            kind TEXT,
            label TEXT
        )
        """)
        self.conn.commit()

    def add_quest(self, quest: Dict[str, Any]) -> int:
        c = self.conn.cursor()
        c.execute("""
        INSERT INTO quests (title,difficulty,reward,description,deadline)
        VALUES (?, ?, ?, ?, ?)
        """, (quest['title'], quest['difficulty'], quest['reward'], quest['description'], quest['deadline']))
        quest_id = c.lastrowid
        self.conn.commit()
        return quest_id

    def get_quest(self, quest_id: int) -> Optional[Dict[str, Any]]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM quests WHERE id=?", (quest_id,))
        row = c.fetchone()
        if row:
            keys = [d[0] for d in c.description]
            return dict(zip(keys, row))
        return None

    def add_location(self, quest_id: int, x: float, y: float, kind: str, label: str):
        c = self.conn.cursor()
        c.execute("""
        INSERT INTO locations (quest_id,x,y,kind,label) VALUES (?, ?, ?, ?, ?)
        """, (quest_id, x, y, kind, label))
        self.conn.commit()
