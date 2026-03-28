# Blackout Predictor

Flask-powered outage prediction playground with:
- Digital Twin what-if simulation APIs
- Voice-style Outage Oracle responses
- Smart inverter negotiation API
- Shareable Outage Story generation API
- SQLite-backed history for twins and stories
- Voice and channel integration hooks (WhatsApp/Alexa)

## Run

```bash
python app.py
```

Then open [http://127.0.0.1:5000](http://127.0.0.1:5000).

## New Backend Endpoints

- `GET /api/v2/metrics` - live grid metrics for dashboard cards.
- `POST /api/v2/digital-twin/analyze` - outage what-if simulation for house/neighborhood twin.
- `POST /api/v2/digital-twin/vision-analyze` - camera-frame risk inference payload.
- `GET /api/v2/digital-twin/history` - list persisted digital twin sessions.
- `POST /api/v2/oracle/respond` - voice-agent response payload (persona + urgency).
- `POST /api/v2/oracle/companion` - conversational voice companion response with action hints.
- `POST /api/v2/inverter/negotiate` - smart inverter/loads negotiation actions.
- `POST /api/v2/outage-story` - story beats + viral caption payload for share cards/videos.
- `GET /api/v2/outage-story/history` - list persisted outage stories.
- `POST /api/v2/voice/tts` - text-to-speech hook payload.
- `POST /api/v2/voice/stt` - speech-to-text hook payload.
- `POST /api/v2/integrations/whatsapp/webhook` - WhatsApp webhook handler stub.
- `POST /api/v2/integrations/alexa` - Alexa intent handler stub.

## Backend Structure

- `app.py` - Flask app entrypoint + UI template.
- `routes/api_v2.py` - all v2 API routes using a Flask blueprint.
- `services/simulation.py` - grid metrics, outage simulation, and vision-frame analysis.
- `services/oracle.py` - oracle speech generation + inverter negotiation logic.
- `services/storage.py` - SQLite initialization and CRUD helpers.
- `services/integrations.py` - TTS/STT + WhatsApp/Alexa integration hooks.

SQLite file is created at `data/blackout_predictor.db` automatically on startup.

## Chrome Voice Troubleshooting

- Use Chrome/Edge on HTTPS or `http://127.0.0.1:5000` so microphone and speech APIs are allowed.
- Click **Start Live Stream** once before using Oracle voice controls so the browser can initialize voices.
- If `Ask Oracle` shows microphone errors, allow mic permission in the browser site settings and retry.
- If `Speak` is silent, verify tab/system volume and disable strict autoplay blockers for local development.