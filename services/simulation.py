import random
from datetime import datetime

from services.utils import clamp

DEFAULT_APPLIANCES = [
    {"name": "WiFi Router", "watts": 10, "priority": 1},
    {"name": "Phone Charger", "watts": 20, "priority": 1},
    {"name": "LED Lights", "watts": 40, "priority": 1},
    {"name": "Ceiling Fan", "watts": 75, "priority": 2},
    {"name": "Refrigerator", "watts": 150, "priority": 2},
    {"name": "Washing Machine", "watts": 500, "priority": 3},
    {"name": "Air Conditioner", "watts": 1500, "priority": 3},
    {"name": "Geyser", "watts": 2000, "priority": 4},
]


def get_grid_metrics():
    model_a = random.uniform(12, 25)
    model_b = random.uniform(8, 20)
    rain_factor = random.uniform(0.9, 1.18)
    risk = round(clamp(((0.6 * model_a) + (0.4 * model_b)) * rain_factor, 4, 99), 2)
    hz = round(49.88 + random.uniform(0, 0.18), 2)
    # Calculate a realistic live savings metric (e.g., ₹150 - ₹500 range instead of ₹60k+)
    savings_val = ((100 - risk) * 4.85) + random.uniform(25.0, 75.0)
    savings = f"₹{savings_val:,.2f}"
    oracle = (
        "Grid stable. Keep critical loads prioritized."
        if risk < 40
        else "Weather stress rising. Pre-cool fridge and reduce heavy loads."
    )
    return {"risk": risk, "hz": hz, "savings": savings, "oracle": oracle}


def simulate_outage(hour, rain, battery_pct, appliances=None):
    appliance_pool = sorted(appliances or DEFAULT_APPLIANCES, key=lambda x: x["priority"])
    battery_wh = max(100, (battery_pct / 100) * 1200)
    weather_multiplier = 1 + (rain / 100) * 0.35
    peak_multiplier = 1.15 if 18 <= hour <= 22 else 1.0
    remaining_wh = battery_wh
    timeline = []

    for item in appliance_pool:
        adjusted_watts = item["watts"] * weather_multiplier * peak_multiplier
        hours_left = 0 if adjusted_watts <= 0 else remaining_wh / adjusted_watts
        survives = hours_left >= 2.0
        timeline.append(
            {
                "appliance": item["name"],
                "watts": item["watts"],
                "adjusted_watts": round(adjusted_watts, 2),
                "survives": survives,
                "estimated_hours": round(max(0, min(hours_left, 12)), 2),
            }
        )
        if survives:
            remaining_wh = max(0, remaining_wh - (adjusted_watts * 2.0))
        else:
            remaining_wh = max(0, remaining_wh - (adjusted_watts * 0.5))

    survivors = [t["appliance"] for t in timeline if t["survives"]]
    failed = [t["appliance"] for t in timeline if not t["survives"]]
    return {
        "input": {"hour": hour, "rain": rain, "battery_pct": battery_pct},
        "battery_wh": round(battery_wh, 2),
        "survivor_count": len(survivors),
        "failed_count": len(failed),
        "survivors": survivors,
        "failed": failed,
        "timeline": timeline,
        "estimated_blackout_hours": round(sum(t["estimated_hours"] for t in timeline[:2]) / 2, 2),
    }


def build_digital_twin_analysis(body):
    hour = int(clamp(body.get("outage_hour", 19), 0, 23))
    rain = int(clamp(body.get("rain_intensity", 50), 0, 100))
    battery_pct = int(clamp(body.get("battery_pct", 70), 0, 100))
    result = simulate_outage(hour, rain, battery_pct, body.get("appliances"))
    result["grid_risk"] = round(clamp((rain * 0.55) + (hour * 1.2), 5, 99), 2)
    result["digital_twin"] = {
        "scene_label": body.get("scene_label", "Home block"),
        "roof_area_m2": body.get("roof_area_m2", 55),
        "solar_wakeup_recommended": rain < 65 and hour >= 15,
        "captured_at": datetime.utcnow().isoformat() + "Z",
    }
    return result


def analyze_camera_frame(body):
    brightness = float(clamp(body.get("brightness", 0.5), 0, 1))
    cloud_cover = float(clamp(body.get("cloud_cover", 0.4), 0, 1))
    poles_visible = int(clamp(body.get("power_poles_visible", 2), 0, 20))
    scene = body.get("scene_label", "Neighborhood")

    structural_risk = round((cloud_cover * 50) + (brightness < 0.25) * 20 + (poles_visible < 2) * 15, 2)
    inferred_zone = "HIGH RISK ZONE" if structural_risk >= 55 else "WATCH ZONE"
    return {
        "scene_label": scene,
        "frame_analysis": {
            "brightness": brightness,
            "cloud_cover": cloud_cover,
            "power_poles_visible": poles_visible,
            "risk_from_vision": structural_risk,
            "zone": inferred_zone,
        },
        "recommendations": [
            "Prioritize refrigerator and fans on backup",
            "Pre-cool fridge before expected outage window",
            "Enable inverter critical-load mode",
        ],
    }
