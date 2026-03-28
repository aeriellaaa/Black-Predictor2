from services.utils import clamp


def generate_oracle_line(name, risk, battery_pct, language, persona):
    lang = language.lower() if language.lower() in {"tamil", "hindi"} else "english"
    style = "casual" if persona.lower() in {"auntie", "casual"} else "formal"
    urgency = "high" if risk >= 70 else "medium" if risk >= 40 else "low"

    if style == "casual":
        responses = {
            "english": f"Listen dear {name}, rain is coming soon. Risk is {risk} percent and battery is at {battery_pct} percent. Fridge can survive if you act now, but washing machine and geyser are probably toast.",
            "hindi": f"Arre suno {name}, jaldi baarish aane wali hai. Risk {risk} percent hai aur battery {battery_pct} percent pe hai. Abhi dhyan doge toh fridge chal jayega, lekin washing machine aur geyser ka mushkil hai.",
            "tamil": f"Aiyo kelappa {name}, mazhai vara poguthu. Risk {risk} percent, battery {battery_pct} percent thaan irukku. Ippo edhavathu panna fridge thappikkum, aana washing machine-um geyser-um gaali thaan."
        }
    else:
        responses = {
            "english": f"Update {name}: Outage risk is {risk} percent with battery at {battery_pct} percent. Recommend critical-load mode, load shedding for high wattage devices, and early solar wake.",
            "hindi": f"Update {name}: Outage ka risk {risk} percent hai, aur battery capacity {battery_pct} percent hai. Humari salah hai ki critical-load mode, bhari devices ke liye load shedding, aur early solar wake shuru karein.",
            "tamil": f"Update {name}: Outage risk {risk} sadhaveedathil um, matrum battery {battery_pct} sadhaveedathil um ullathu. Nangal critical-load mode, adhigam minsaaram thevaipadum devices-virku load shedding, matrum early solar wake pariburaikkikirom."
        }

    return {"speech": responses[lang], "urgency": urgency, "voice_locale": lang.capitalize()}


def build_oracle_response(body):
    name = body.get("name", "Akshata")
    risk = int(clamp(body.get("risk", 50), 0, 100))
    battery_pct = int(clamp(body.get("battery_pct", 70), 0, 100))
    language = body.get("language", "English")
    persona = body.get("persona", "auntie")
    return generate_oracle_line(name, risk, battery_pct, language, persona)


def build_voice_companion_response(body):
    transcript = body.get("transcript", "").strip()
    name = body.get("name", "Akshata")
    language = body.get("language", "Tamil")
    persona = body.get("persona", "auntie")
    risk = int(clamp(body.get("risk", 55), 0, 100))
    battery_pct = int(clamp(body.get("battery_pct", 70), 0, 100))

    base = generate_oracle_line(name, risk, battery_pct, language, persona)
    lower = transcript.lower()
    actions = []

    if "inverter" in lower or "critical" in lower or "save battery" in lower:
        actions.append({"device": "inverter", "action": "set_mode", "value": "critical_loads"})
    if "geyser" in lower:
        actions.append({"device": "geyser", "action": "sleep_mode", "value": True})
    if "solar" in lower:
        actions.append({"device": "solar_controller", "action": "wake_early", "value": True})

    if transcript:
        reply = (
            f"{base['speech']} I heard you say: {transcript}. "
            f"{'I already queued smart actions for your devices.' if actions else 'Tell me if you want inverter, solar, or geyser automation.'}"
        )
    else:
        reply = base["speech"]

    return {
        "speech": reply,
        "urgency": base["urgency"],
        "voice_locale": base["voice_locale"],
        "actions": actions,
        "heard_text": transcript,
    }


def negotiate_inverter(body):
    target = body.get("target_mode", "critical_loads")
    risk = int(clamp(body.get("risk", 50), 0, 100))
    commands = [
        {"device": "inverter", "action": "set_mode", "value": target},
        {"device": "geyser", "action": "sleep_mode", "value": True},
        {"device": "solar_controller", "action": "wake_early", "value": risk >= 45},
    ]
    outcome = "accepted" if risk >= 35 else "deferred"
    return {"outcome": outcome, "commands": commands}
