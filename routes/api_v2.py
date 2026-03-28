from flask import Blueprint, jsonify, request

from services.integrations import alexa_webhook, stt_transcribe, tts_synthesize, whatsapp_webhook
from services.oracle import build_oracle_response, build_voice_companion_response, negotiate_inverter
from services.simulation import analyze_camera_frame, build_digital_twin_analysis, get_grid_metrics, simulate_outage
from services.storage import list_stories, list_twins, save_story, save_twin
from services.utils import clamp

api_v2 = Blueprint("api_v2", __name__, url_prefix="/api/v2")


@api_v2.get("/metrics")
def metrics():
    return jsonify(get_grid_metrics())


@api_v2.post("/digital-twin/analyze")
def digital_twin_analyze():
    body = request.get_json(silent=True) or {}
    result = build_digital_twin_analysis(body)
    save_id = save_twin(result["digital_twin"]["scene_label"], result)
    result["saved_twin_id"] = save_id
    return jsonify(result)


@api_v2.post("/digital-twin/vision-analyze")
def digital_twin_vision_analyze():
    body = request.get_json(silent=True) or {}
    result = analyze_camera_frame(body)
    save_id = save_twin(result["scene_label"], result)
    return jsonify({"analysis": result, "saved_twin_id": save_id})


@api_v2.get("/digital-twin/history")
def digital_twin_history():
    limit = int(clamp(request.args.get("limit", 20), 1, 100))
    return jsonify({"items": list_twins(limit)})


@api_v2.post("/oracle/respond")
def oracle_respond():
    body = request.get_json(silent=True) or {}
    return jsonify(build_oracle_response(body))


@api_v2.post("/oracle/companion")
def oracle_companion():
    body = request.get_json(silent=True) or {}
    result = build_voice_companion_response(body)
    if result.get("actions"):
        result["negotiation"] = negotiate_inverter({"risk": body.get("risk", 55), "target_mode": "critical_loads"})
    return jsonify(result)


@api_v2.post("/inverter/negotiate")
def inverter_negotiate():
    body = request.get_json(silent=True) or {}
    return jsonify(negotiate_inverter(body))


@api_v2.post("/outage-story")
def outage_story():
    body = request.get_json(silent=True) or {}
    sim = simulate_outage(
        int(clamp(body.get("outage_hour", 19), 0, 23)),
        int(clamp(body.get("rain_intensity", 50), 0, 100)),
        int(clamp(body.get("battery_pct", 70), 0, 100)),
    )
    story = {
        "title": "My Outage Story",
        "hook": f"My home survived {sim['estimated_blackout_hours']}h blackout with smart load shedding.",
        "beats": [
            "Storm alert received",
            f"Outage hit at {body.get('outage_hour', 19)}:00",
            f"Saved: {', '.join(sim['survivors'][:3]) or 'None'}",
            f"Failed first: {sim['failed'][0] if sim['failed'] else 'No failures'}",
        ],
        "share_caption": "Powered by Error 203 #BlackoutPredictor",
    }
    story_id = save_story(story["title"], story["hook"], {"simulation": sim, "story": story})
    return jsonify({"simulation": sim, "story": story, "story_id": story_id})


@api_v2.get("/outage-story/history")
def outage_story_history():
    limit = int(clamp(request.args.get("limit", 20), 1, 100))
    return jsonify({"items": list_stories(limit)})


@api_v2.post("/voice/tts")
def voice_tts():
    body = request.get_json(silent=True) or {}
    return jsonify(tts_synthesize(body))


@api_v2.post("/voice/stt")
def voice_stt():
    body = request.get_json(silent=True) or {}
    return jsonify(stt_transcribe(body))


@api_v2.post("/integrations/whatsapp/webhook")
def integrations_whatsapp_webhook():
    body = request.get_json(silent=True) or {}
    return jsonify(whatsapp_webhook(body))


@api_v2.post("/integrations/alexa")
def integrations_alexa():
    body = request.get_json(silent=True) or {}
    return jsonify(alexa_webhook(body))
