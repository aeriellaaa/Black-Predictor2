"""
Add this to your services/storage.py init_db() function.
Run once on startup to create the inverter_sessions table.
"""

INVERTER_SESSIONS_SCHEMA = """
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
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

# ── ADD THIS FUNCTION to storage.py ──────────────────────────────────────────

def save_inverter_session(data: dict):
    """Save a completed inverter intelligence run to SQLite."""
    import json
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO inverter_sessions (
            zone, capacity_kwh, charge_pct, appliances,
            outage_risk_pct, outage_duration_hours,
            survival_hours, will_survive,
            kept_appliances, cut_appliances,
            money_saved_inr, co2_avoided_kg,
            oracle_message, persona, language
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data.get("zone"),
        data.get("inverter", {}).get("capacity_kwh"),
        data.get("inverter", {}).get("charge_pct"),
        json.dumps(data.get("negotiation", {}).get("kept_appliances", []) +
                   data.get("negotiation", {}).get("cut_appliances", [])),
        data.get("outage_risk_pct"),
        data.get("predicted_outage_duration_hours"),
        data.get("negotiation", {}).get("survival_hours"),
        int(data.get("negotiation", {}).get("will_survive", False)),
        json.dumps([a["appliance"] for a in data.get("negotiation", {}).get("kept_appliances", [])]),
        json.dumps([a["appliance"] for a in data.get("negotiation", {}).get("cut_appliances", [])]),
        data.get("savings", {}).get("money_saved_inr"),
        data.get("savings", {}).get("co2_avoided_kg"),
        data.get("oracle_message"),
        data.get("persona", "default"),
        data.get("language", "English")
    ))
    conn.commit()
    conn.close()


def get_inverter_history(zone: str = None, limit: int = 20) -> list:
    """Fetch past inverter sessions from SQLite."""
    import json
    conn = get_db_connection()
    cursor = conn.cursor()
    if zone:
        cursor.execute("""
            SELECT * FROM inverter_sessions
            WHERE zone = ?
            ORDER BY created_at DESC LIMIT ?
        """, (zone, limit))
    else:
        cursor.execute("""
            SELECT * FROM inverter_sessions
            ORDER BY created_at DESC LIMIT ?
        """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]
