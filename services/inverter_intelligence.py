"""
services/inverter_intelligence.py
Blackout Predictor — Inverter Intelligence & Business Model Layer
Team Error 203 | HackTrax 2.0
"""

import anthropic
import json
from datetime import datetime, timedelta
from services.storage import get_conn

# ── APPLIANCE WATTAGE DATABASE ────────────────────────────────────────────────
APPLIANCE_WATTAGE = {
    "fridge":          {"watts": 150,  "priority": 1, "category": "essential"},
    "router":          {"watts": 10,   "priority": 2, "category": "essential"},
    "phone_charging":  {"watts": 20,   "priority": 3, "category": "essential"},
    "fan":             {"watts": 75,   "priority": 4, "category": "comfort"},
    "lights":          {"watts": 40,   "priority": 5, "category": "comfort"},
    "laptop":          {"watts": 65,   "priority": 6, "category": "comfort"},
    "tv":              {"watts": 120,  "priority": 7, "category": "comfort"},
    "washing_machine": {"watts": 500,  "priority": 8, "category": "non_essential"},
    "geyser":          {"watts": 2000, "priority": 9, "category": "non_essential"},
    "ac":              {"watts": 1500, "priority": 10, "category": "non_essential"},
    "microwave":       {"watts": 1200, "priority": 11, "category": "non_essential"},
    "iron":            {"watts": 1000, "priority": 12, "category": "non_essential"},
}

# ── INVERTER PROFILES ─────────────────────────────────────────────────────────
INVERTER_PROFILES = {
    "small":   {"capacity_kwh": 1.5,  "typical_homes": "1BHK / basic"},
    "medium":  {"capacity_kwh": 3.5,  "typical_homes": "2BHK / standard"},
    "large":   {"capacity_kwh": 7.5,  "typical_homes": "3BHK / premium"},
    "solar":   {"capacity_kwh": 10.0, "typical_homes": "Solar + battery hybrid"},
}


# ══════════════════════════════════════════════════════════════════════════════
# CORE CALCULATION ENGINE
# ══════════════════════════════════════════════════════════════════════════════

def calculate_available_energy(capacity_kwh: float, charge_pct: float) -> float:
    """Returns available energy in Wh."""
    # Usable energy = 80% of rated capacity (lead-acid safe DoD)
    usable_factor = 0.80
    return capacity_kwh * 1000 * (charge_pct / 100) * usable_factor


def calculate_load(appliances: list) -> dict:
    """Calculate total wattage for given appliance list."""
    total_watts = 0
    breakdown = {}
    for appliance in appliances:
        key = appliance.lower().replace(" ", "_")
        if key in APPLIANCE_WATTAGE:
            w = APPLIANCE_WATTAGE[key]["watts"]
            total_watts += w
            breakdown[appliance] = w
    return {"total_watts": total_watts, "breakdown": breakdown}


def calculate_survival_time(available_wh: float, load_watts: float) -> float:
    """Returns survival time in hours."""
    if load_watts == 0:
        return 999.0
    return round(available_wh / load_watts, 2)


def smart_load_negotiation(
    capacity_kwh: float,
    charge_pct: float,
    appliances: list,
    predicted_outage_hours: float
) -> dict:
    """
    Core inverter negotiation engine.
    Decides which appliances to cut to survive the predicted outage duration.
    Returns survival plan with cut/keep decisions.
    """
    available_wh = calculate_available_energy(capacity_kwh, charge_pct)

    # Sort appliances by priority (keep essential first)
    sorted_appliances = sorted(
        [a for a in appliances if a.lower().replace(" ", "_") in APPLIANCE_WATTAGE],
        key=lambda x: APPLIANCE_WATTAGE[x.lower().replace(" ", "_")]["priority"]
    )

    kept = []
    cut = []
    running_watts = 0

    for appliance in sorted_appliances:
        key = appliance.lower().replace(" ", "_")
        w = APPLIANCE_WATTAGE[key]["watts"]
        test_load = running_watts + w
        survival_hours = calculate_survival_time(available_wh, test_load)

        if survival_hours >= predicted_outage_hours:
            kept.append({
                "appliance": appliance,
                "watts": w,
                "category": APPLIANCE_WATTAGE[key]["category"]
            })
            running_watts = test_load
        else:
            cut.append({
                "appliance": appliance,
                "watts": w,
                "category": APPLIANCE_WATTAGE[key]["category"],
                "reason": f"Adding this cuts survival to {round(survival_hours,1)}h (need {predicted_outage_hours}h)"
            })

    final_survival_hours = calculate_survival_time(available_wh, running_watts)

    # Battery health warning
    battery_warning = None
    if charge_pct == 100 and predicted_outage_hours < 1:
        battery_warning = "Inverter kept at 100% charge continuously — consider float mode to extend battery lifespan."

    return {
        "available_energy_wh": round(available_wh, 1),
        "kept_appliances": kept,
        "cut_appliances": cut,
        "total_running_watts": running_watts,
        "survival_hours": final_survival_hours,
        "outage_duration_hours": predicted_outage_hours,
        "will_survive": final_survival_hours >= predicted_outage_hours,
        "battery_warning": battery_warning,
        "margin_hours": round(final_survival_hours - predicted_outage_hours, 2)
    }


# ══════════════════════════════════════════════════════════════════════════════
# PRE-COOLING STRATEGY
# ══════════════════════════════════════════════════════════════════════════════

def generate_precooling_strategy(
    outage_predicted_in_hours: float,
    outage_duration_hours: float,
    current_temp_celsius: float,
    has_ac: bool
) -> dict:
    """
    The killer feature — pre-cool your room before the outage hits.
    Saves inverter by using grid power to cool, then cutting AC during outage.
    """
    if not has_ac:
        return {"strategy": "No AC detected. Use fans on inverter during outage."}

    # Room thermal mass — stays cool ~2hrs after AC off (varies by insulation)
    thermal_mass_hours = 2.0
    ac_cutoff_before_outage_mins = 5

    # When to blast AC (pre-cool window)
    precool_start = outage_predicted_in_hours - (thermal_mass_hours + ac_cutoff_before_outage_mins / 60)
    precool_end = outage_predicted_in_hours - (ac_cutoff_before_outage_mins / 60)

    # Energy saved by not running AC on inverter
    ac_watts = APPLIANCE_WATTAGE["ac"]["watts"]
    energy_saved_wh = ac_watts * min(outage_duration_hours, thermal_mass_hours)

    now = datetime.now()
    precool_start_time = now + timedelta(hours=max(0, precool_start))
    precool_end_time = now + timedelta(hours=max(0, precool_end))

    return {
        "strategy": "pre_cool",
        "precool_start": precool_start_time.strftime("%I:%M %p"),
        "precool_end": precool_end_time.strftime("%I:%M %p"),
        "set_temperature_celsius": 18,
        "thermal_comfort_hours": thermal_mass_hours,
        "energy_saved_wh": round(energy_saved_wh, 1),
        "energy_saved_kwh": round(energy_saved_wh / 1000, 3),
        "instructions": [
            f"Set AC to 18°C at {precool_start_time.strftime('%I:%M %p')} — blast it on grid power",
            f"Cut AC at {precool_end_time.strftime('%I:%M %p')} (5 mins before outage)",
            "Room stays cool for ~2 hours from thermal mass alone",
            f"Inverter saves {round(energy_saved_wh/1000, 2)} kWh by not running AC",
            "Switch to fan-only on inverter after thermal comfort fades"
        ]
    }


# ══════════════════════════════════════════════════════════════════════════════
# SOLAR DIVERSION ENGINE
# ══════════════════════════════════════════════════════════════════════════════

def solar_diversion_strategy(
    solar_generating_kw: float,
    current_consumption_kw: float,
    battery_charge_pct: float,
    outage_risk_pct: float,
    outage_predicted_in_hours: float
) -> dict:
    """
    For solar + inverter users.
    Decides whether to export to grid or store in battery based on outage risk.
    """
    excess_solar_kw = max(0, solar_generating_kw - current_consumption_kw)
    time_to_full_charge_hours = None

    # How long to charge from current % to 100% with excess solar
    if excess_solar_kw > 0 and battery_charge_pct < 100:
        remaining_capacity_kwh = 3.5 * (1 - battery_charge_pct / 100)  # assume 3.5kWh
        time_to_full_charge_hours = round(remaining_capacity_kwh / excess_solar_kw, 1)

    # Decision logic
    if outage_risk_pct >= 70 and battery_charge_pct < 90:
        decision = "STORE"
        reason = f"Outage risk is {outage_risk_pct}% in {outage_predicted_in_hours}h. Stop exporting. Charge battery NOW."
        action = "Divert all excess solar to battery. Do not export to grid."
    elif outage_risk_pct >= 40 and battery_charge_pct < 50:
        decision = "STORE"
        reason = f"Medium risk ({outage_risk_pct}%) with low battery ({battery_charge_pct}%). Prioritise storage."
        action = "Reduce grid export. Charge battery to at least 80% before outage window."
    elif battery_charge_pct >= 95:
        decision = "EXPORT"
        reason = "Battery nearly full. Low outage risk. Safe to export excess to grid."
        action = "Continue normal export. Monitor outage risk updates."
    else:
        decision = "BALANCED"
        reason = "Moderate conditions. Split solar between storage and export."
        action = "Store 60%, export 40% of excess solar generation."

    return {
        "decision": decision,
        "reason": reason,
        "action": action,
        "excess_solar_kw": round(excess_solar_kw, 2),
        "time_to_full_charge_hours": time_to_full_charge_hours,
        "potential_savings_inr": round(excess_solar_kw * outage_predicted_in_hours * 8.5, 2),
        # ₹8.5/kWh average diesel generator cost
        "co2_avoided_kg": round(excess_solar_kw * outage_predicted_in_hours * 0.82, 2),
    }


# ══════════════════════════════════════════════════════════════════════════════
# BATTERY HEALTH MONITOR
# ══════════════════════════════════════════════════════════════════════════════

def battery_health_analysis(zone: str) -> dict:
    """
    Reads SQLite history for a zone and detects battery abuse patterns.
    Flags trickle overcharge, deep discharge cycles, etc.
    """
    conn = get_conn()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT charge_pct, survival_hours, created_at
        FROM inverter_sessions
        WHERE zone = ?
        ORDER BY created_at DESC
        LIMIT 30
    """, (zone,))
    sessions = cursor.fetchall()
    conn.close()

    if not sessions:
        return {"status": "no_data", "message": "No historical sessions found for this zone."}

    charges = [s[0] for s in sessions]
    avg_charge = sum(charges) / len(charges)
    times_below_20 = sum(1 for c in charges if c < 20)
    times_at_100 = sum(1 for c in charges if c >= 95)

    warnings = []
    recommendations = []

    # Trickle overcharge warning
    if times_at_100 > len(charges) * 0.7:
        warnings.append("Battery kept at 100% charge more than 70% of the time")
        recommendations.append(
            "Switch inverter to 'float mode' during low-risk periods. "
            "Keeping lead-acid batteries at 100% continuously reduces lifespan by 30-40%."
        )

    # Deep discharge warning
    if times_below_20 > 3:
        warnings.append(f"Battery discharged below 20% on {times_below_20} recent occasions")
        recommendations.append(
            "Avoid discharging below 20% for lead-acid batteries. "
            "Set inverter low-battery cutoff to 25% to extend battery life."
        )

    # Estimated remaining battery life
    base_life_years = 5
    penalty = (times_at_100 / max(1, len(charges))) * 2 + (times_below_20 / max(1, len(charges))) * 1.5
    estimated_remaining = max(1, round(base_life_years - penalty, 1))

    return {
        "sessions_analysed": len(sessions),
        "average_charge_pct": round(avg_charge, 1),
        "times_at_full_charge": times_at_100,
        "times_deep_discharged": times_below_20,
        "warnings": warnings,
        "recommendations": recommendations,
        "estimated_remaining_life_years": estimated_remaining,
        "battery_health_score": max(0, min(100, round(100 - penalty * 15))),
    }


# ══════════════════════════════════════════════════════════════════════════════
# CLAUDE AI — INVERTER ORACLE
# ══════════════════════════════════════════════════════════════════════════════

def generate_inverter_oracle_message(
    negotiation_result: dict,
    precooling: dict,
    solar: dict,
    outage_risk_pct: float,
    zone: str,
    persona: str = "default",
    language: str = "English"
) -> str:
    """
    Uses Claude API to generate a natural language inverter advisory.
    Persona options: default, auntie, engineer, student
    """
    client = anthropic.Anthropic()

    persona_instructions = {
        "auntie": "Speak like a warm, concerned Indian auntie. Use simple words. Be direct. Add some urgency but keep it friendly. You can use light Tamil/Hindi words naturally.",
        "engineer": "Speak like a precise electrical engineer. Use technical terms. Be data-driven. Give exact numbers.",
        "student": "Speak like a helpful older sibling explaining to a college student. Casual, clear, no jargon.",
        "default": "Speak clearly and helpfully. Be direct and practical."
    }

    kept = [a["appliance"] for a in negotiation_result.get("kept_appliances", [])]
    cut = [a["appliance"] for a in negotiation_result.get("cut_appliances", [])]
    survival = negotiation_result.get("survival_hours", 0)
    will_survive = negotiation_result.get("will_survive", False)
    battery_warning = negotiation_result.get("battery_warning")

    prompt = f"""
You are an AI inverter advisor for Blackout Predictor.
Zone: {zone}
Outage Risk: {outage_risk_pct}%
Inverter Survival: {survival} hours
Outage Duration: {negotiation_result.get('outage_duration_hours', 'unknown')} hours
Will Survive: {"YES" if will_survive else "NO — take action NOW"}

Appliances to KEEP running: {', '.join(kept) if kept else 'None'}
Appliances to CUT: {', '.join(cut) if cut else 'None'}

Pre-cooling available: {"YES — " + precooling.get('precool_start','') + " to " + precooling.get('precool_end','') if precooling.get('strategy') == 'pre_cool' else 'No AC detected'}

Solar diversion: {solar.get('decision','N/A')} — {solar.get('reason','N/A')}

Battery warning: {battery_warning if battery_warning else 'None'}

Persona: {persona_instructions.get(persona, persona_instructions['default'])}
Language: {language}

Generate a SHORT, actionable inverter advisory (max 5 sentences).
Tell the user:
1. What to do RIGHT NOW with their inverter
2. Which appliances to cut (if any)
3. Pre-cooling tip (if applicable)
4. Whether they will survive the outage
Do NOT use bullet points. Speak naturally.
"""

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}]
    )

    return message.content[0].text


# ══════════════════════════════════════════════════════════════════════════════
# FULL INVERTER INTELLIGENCE PIPELINE
# ══════════════════════════════════════════════════════════════════════════════

def run_inverter_intelligence(
    zone: str,
    capacity_kwh: float,
    charge_pct: float,
    appliances: list,
    outage_risk_pct: float,
    outage_predicted_in_hours: float,
    predicted_outage_duration_hours: float,
    current_temp_celsius: float = 32.0,
    solar_generating_kw: float = 0.0,
    current_consumption_kw: float = 0.5,
    persona: str = "default",
    language: str = "English"
) -> dict:
    """
    Master function — runs the complete inverter intelligence pipeline.
    Call this from your Flask route.
    """

    # Step 1 — Load negotiation
    negotiation = smart_load_negotiation(
        capacity_kwh=capacity_kwh,
        charge_pct=charge_pct,
        appliances=appliances,
        predicted_outage_hours=predicted_outage_duration_hours
    )

    # Step 2 — Pre-cooling strategy
    has_ac = "ac" in [a.lower().replace(" ", "_") for a in appliances]
    precooling = generate_precooling_strategy(
        outage_predicted_in_hours=outage_predicted_in_hours,
        outage_duration_hours=predicted_outage_duration_hours,
        current_temp_celsius=current_temp_celsius,
        has_ac=has_ac
    )

    # Step 3 — Solar diversion
    solar = solar_diversion_strategy(
        solar_generating_kw=solar_generating_kw,
        current_consumption_kw=current_consumption_kw,
        battery_charge_pct=charge_pct,
        outage_risk_pct=outage_risk_pct,
        outage_predicted_in_hours=outage_predicted_in_hours
    )

    # Step 4 — Battery health
    health = battery_health_analysis(zone)

    # Step 5 — Cost savings calculation
    generator_cost_per_hour_inr = 80  # ₹80/hour diesel generator
    co2_per_hour_kg = 2.4
    hours_avoided = min(predicted_outage_duration_hours, negotiation["survival_hours"])
    savings_inr = round(hours_avoided * generator_cost_per_hour_inr, 2)
    co2_avoided = round(hours_avoided * co2_per_hour_kg, 2)

    # Step 6 — Claude Oracle message
    oracle_message = generate_inverter_oracle_message(
        negotiation_result=negotiation,
        precooling=precooling,
        solar=solar,
        outage_risk_pct=outage_risk_pct,
        zone=zone,
        persona=persona,
        language=language
    )

    return {
        "zone": zone,
        "timestamp": datetime.now().isoformat(),
        "outage_risk_pct": outage_risk_pct,
        "outage_predicted_in_hours": outage_predicted_in_hours,
        "predicted_outage_duration_hours": predicted_outage_duration_hours,
        "inverter": {
            "capacity_kwh": capacity_kwh,
            "charge_pct": charge_pct,
            "available_energy_wh": negotiation["available_energy_wh"],
        },
        "negotiation": negotiation,
        "precooling_strategy": precooling,
        "solar_strategy": solar,
        "battery_health": health,
        "savings": {
            "generator_hours_avoided": hours_avoided,
            "money_saved_inr": savings_inr,
            "co2_avoided_kg": co2_avoided,
        },
        "oracle_message": oracle_message,
    }
