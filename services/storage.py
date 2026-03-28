import json
import sqlite3
from datetime import datetime
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent.parent / "data" / "blackout_predictor.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS digital_twins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scene_label TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS outage_stories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                hook TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS inverter_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                zone TEXT NOT NULL,
                capacity_kwh REAL,
                charge_pct REAL,
                appliances TEXT,
                outage_risk_pct REAL,
                outage_duration_hours REAL,
                survival_hours REAL,
                will_survive INTEGER,
                kept_appliances TEXT,
                cut_appliances TEXT,
                money_saved_inr REAL,
                co2_avoided_kg REAL,
                oracle_message TEXT,
                persona TEXT DEFAULT 'default',
                language TEXT DEFAULT 'English',
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_twin(scene_label, payload):
    created_at = datetime.utcnow().isoformat() + "Z"
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO digital_twins (scene_label, payload_json, created_at) VALUES (?, ?, ?)",
            (scene_label, json.dumps(payload), created_at),
        )
        conn.commit()
        return cur.lastrowid


def list_twins(limit=20):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, scene_label, payload_json, created_at FROM digital_twins ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [
        {
            "id": row["id"],
            "scene_label": row["scene_label"],
            "payload": json.loads(row["payload_json"]),
            "created_at": row["created_at"],
        }
        for row in rows
    ]


def save_story(title, hook, payload):
    created_at = datetime.utcnow().isoformat() + "Z"
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO outage_stories (title, hook, payload_json, created_at) VALUES (?, ?, ?, ?)",
            (title, hook, json.dumps(payload), created_at),
        )
        conn.commit()
        return cur.lastrowid


def list_stories(limit=20):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, title, hook, payload_json, created_at FROM outage_stories ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [
        {
            "id": row["id"],
            "title": row["title"],
            "hook": row["hook"],
            "payload": json.loads(row["payload_json"]),
            "created_at": row["created_at"],
        }
        for row in rows
    ]


def save_inverter_session(data: dict):
    created_at = datetime.utcnow().isoformat() + "Z"
    with get_conn() as conn:
        conn.execute("""
            INSERT INTO inverter_sessions (
                zone, capacity_kwh, charge_pct, appliances,
                outage_risk_pct, outage_duration_hours,
                survival_hours, will_survive,
                kept_appliances, cut_appliances,
                money_saved_inr, co2_avoided_kg,
                oracle_message, persona, language, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get("zone", "unknown"),
            data.get("inverter", {}).get("capacity_kwh", 0),
            data.get("inverter", {}).get("charge_pct", 0),
            json.dumps(data.get("negotiation", {}).get("kept_appliances", []) +
                       data.get("negotiation", {}).get("cut_appliances", [])),
            data.get("outage_risk_pct", 0),
            data.get("predicted_outage_duration_hours", 0),
            data.get("negotiation", {}).get("survival_hours", 0),
            int(data.get("negotiation", {}).get("will_survive", False)),
            json.dumps([a["appliance"] for a in data.get("negotiation", {}).get("kept_appliances", [])]),
            json.dumps([a["appliance"] for a in data.get("negotiation", {}).get("cut_appliances", [])]),
            data.get("savings", {}).get("money_saved_inr", 0),
            data.get("savings", {}).get("co2_avoided_kg", 0),
            data.get("oracle_message", ""),
            data.get("persona", "default"),
            data.get("language", "English"),
            created_at
        ))
        conn.commit()


def get_inverter_history(zone: str = None, limit: int = 20) -> list:
    with get_conn() as conn:
        if zone:
            rows = conn.execute("""
                SELECT * FROM inverter_sessions
                WHERE zone = ?
                ORDER BY created_at DESC LIMIT ?
            """, (zone, limit)).fetchall()
        else:
            rows = conn.execute("""
                SELECT * FROM inverter_sessions
                ORDER BY created_at DESC LIMIT ?
            """, (limit,)).fetchall()
    return [dict(r) for r in rows]
