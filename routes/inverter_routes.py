"""
routes/inverter_routes.py
Blackout Predictor — Inverter Intelligence API Routes
Team Error 203 | HackTrax 2.0

Add to your app.py:
    from routes.inverter_routes import inverter_bp
    app.register_blueprint(inverter_bp)
"""

from flask import Blueprint, request, jsonify
from services.inverter_intelligence import run_inverter_intelligence, battery_health_analysis

inverter_bp = Blueprint("inverter", __name__, url_prefix="/api/v2/inverter")


# ── POST /api/v2/inverter/smart-plan ─────────────────────────────────────────
@inverter_bp.route("/smart-plan", methods=["POST"])
def smart_inverter_plan():
    """
    Full inverter intelligence pipeline.

    Request body:
    {
        "zone": "Chennai Zone 4",
        "capacity_kwh": 3.5,
        "charge_pct": 40,
        "appliances": ["fridge", "ac", "router", "fan", "tv"],
        "outage_risk_pct": 84,
        "outage_predicted_in_hours": 3.0,
        "predicted_outage_duration_hours": 4.0,
        "current_temp_celsius": 38,
        "solar_generating_kw": 0,
        "current_consumption_kw": 0.5,
        "persona": "auntie",
        "language": "Tamil"
    }
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body required"}), 400

    required = ["zone", "capacity_kwh", "charge_pct", "appliances",
                "outage_risk_pct", "outage_predicted_in_hours", "predicted_outage_duration_hours"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {missing}"}), 400

    try:
        result = run_inverter_intelligence(
            zone=data["zone"],
            capacity_kwh=float(data["capacity_kwh"]),
            charge_pct=float(data["charge_pct"]),
            appliances=data["appliances"],
            outage_risk_pct=float(data["outage_risk_pct"]),
            outage_predicted_in_hours=float(data["outage_predicted_in_hours"]),
            predicted_outage_duration_hours=float(data["predicted_outage_duration_hours"]),
            current_temp_celsius=float(data.get("current_temp_celsius", 32)),
            solar_generating_kw=float(data.get("solar_generating_kw", 0)),
            current_consumption_kw=float(data.get("current_consumption_kw", 0.5)),
            persona=data.get("persona", "default"),
            language=data.get("language", "English")
        )
        return jsonify(result), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── GET /api/v2/inverter/battery-health/<zone> ────────────────────────────────
@inverter_bp.route("/battery-health/<zone>", methods=["GET"])
def battery_health(zone):
    """
    Returns battery health analysis for a zone based on SQLite history.
    GET /api/v2/inverter/battery-health/Chennai%20Zone%204
    """
    try:
        result = battery_health_analysis(zone)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── POST /api/v2/inverter/quick-check ────────────────────────────────────────
@inverter_bp.route("/quick-check", methods=["POST"])
def quick_check():
    """
    Lightweight check — just survival time, no Claude call.
    Fast endpoint for dashboard real-time updates.

    Request body:
    {
        "capacity_kwh": 3.5,
        "charge_pct": 10,
        "appliances": ["fridge", "router"],
        "outage_duration_hours": 4
    }
    """
    from services.inverter_intelligence import (
        calculate_available_energy,
        smart_load_negotiation,
        generate_precooling_strategy,
        battery_health_analysis
    )

    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body required"}), 400

    try:
        appliances = data.get("appliances", ["fridge", "router"])
        outage_hours = float(data.get("outage_duration_hours", 4))
        
        result = smart_load_negotiation(
            capacity_kwh=float(data.get("capacity_kwh", 3.5)),
            charge_pct=float(data.get("charge_pct", 50)),
            appliances=appliances,
            predicted_outage_hours=outage_hours
        )
        
        has_ac = "ac" in [a.lower().replace(" ", "_") for a in appliances]
        precool = generate_precooling_strategy(
            outage_predicted_in_hours=0.5, 
            outage_duration_hours=outage_hours, 
            current_temp_celsius=32, 
            has_ac=has_ac
        )

        health = battery_health_analysis("Chennai Zone 4")

        return jsonify({
            "survival_hours": result["survival_hours"],
            "will_survive": result["will_survive"],
            "total_running_watts": result["total_running_watts"],
            "kept": [a["appliance"] for a in result["kept_appliances"]],
            "cut": [a["appliance"] for a in result["cut_appliances"]],
            "margin_hours": result["margin_hours"],
            "precooling": precool,
            "health_warnings": health.get("warnings", [])
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
