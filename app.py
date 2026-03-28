from flask import Flask, jsonify, render_template_string, request, Response
from flask_cors import CORS

from routes.api_v2 import api_v2
from routes.inverter_routes import inverter_bp
from services.simulation import get_grid_metrics
from services.storage import init_db

app = Flask(__name__)
CORS(app)
app.register_blueprint(api_v2)
app.register_blueprint(inverter_bp)
init_db()

@app.route('/api/data')
def api_data():
    return jsonify(get_grid_metrics())

@app.route('/explain')
def explain():
    zone     = request.args.get("zone", "your area")
    risk     = int(request.args.get("risk", 50))
    temp     = request.args.get("temp", "32")
    humidity = request.args.get("humidity", "70")
    wind     = request.args.get("wind", "20")

    # Sassy Tamil auntie Oracle — no Gemini needed, pure Python personality
    if risk >= 70:
        explanation = (
            f"Ayy {zone} yo {risk}% chance of blackout in next 6 hours, enna situation! "
            f"Your fridge will survive maybe 4 hours max, washing machine? Don't even think about it machan. "
            f"Right now — charge your phone FULL, fill water bottles, and start your inverter immediately da!"
        )
        alert = "AIYO HIGH RISK! Charge all devices NOW. Start inverter immediately!"
    elif risk >= 40:
        explanation = (
            f"Careful bro, {zone} showing {risk}% risk! This {temp}°C heat with {humidity}% humidity — "
            f"enna bro this grid, always drama. Your fridge is okay for now, fan also fine, "
            f"but AC and geyser — switch off bro, don't waste the inverter backup. "
            f"Keep devices charged just in case!"
        )
        alert = "Careful bro! Medium risk. Keep devices charged."
    else:
        explanation = (
            f"Chill bro, {zone} is looking stable at only {risk}% risk! "
            f"Weather is {temp}°C, not too bad. All your appliances are safe for now da. "
            f"But still keep your phone charged — auntie always says, better safe than sorry!"
        )
        alert = "Chill bro! Low risk right now."

    return jsonify({
        "explanation": explanation,
        "alert": alert,
        "risk": risk,
        "zone": zone
    })

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route('/favicon.ico')
def favicon():
    # Avoid noisy 404 in console when no favicon is present.
    return Response(status=204)

# --- THE INTERFACE ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Error 203 | Live GridOS</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <style>
        body { background: #00050a; color: #fff; font-family: sans-serif; overflow: hidden; margin: 0; }
        .glass { background: rgba(2, 12, 27, 0.8); backdrop-filter: blur(12px); border: 1px solid rgba(0, 243, 255, 0.15); }
        #boot { position: fixed; inset: 0; z-index: 100; background: #00050a; display: flex; flex-direction: column; align-items: center; justify-content: center; transition: 1s; }
        .mono { font-family: monospace; font-size: 10px; }
        .neon-text { text-shadow: 0 0 15px #ff0055; color: #ff0055 !important; }
    </style>
</head>
<body>
    <div id="boot">
        <h1 class="text-4xl font-black tracking-[0.4em] mb-8 uppercase italic">Error <span class="text-cyan-500">203</span></h1>
        <button onclick="ignite()" class="px-10 py-3 border-2 border-cyan-500 text-cyan-500 uppercase font-bold hover:bg-cyan-500 hover:text-black transition-all">Start Live Stream</button>
    </div>

    <main class="h-screen w-screen p-10 flex flex-col relative z-10 pointer-events-none">
        <div class="flex justify-between items-start pointer-events-auto">
            <div class="flex items-center gap-6">
                <div class="w-1 h-16 bg-cyan-500"></div>
                <div>
                    <h2 class="text-[10px] mono text-cyan-500 tracking-[0.5em] uppercase">Node_01 Connected</h2>
                    <h1 class="text-5xl font-black italic uppercase">Error 203 <span class="font-light text-cyan-400">Live</span></h1>
                    <div class="flex gap-4 mt-4">
                        <button onclick="triggerFault()" class="glass px-4 py-1.5 rounded-full border-red-500/50 text-[10px] mono text-red-500 cursor-pointer hover:bg-red-500/20">⚡ SIMULATE_FAULT</button>
                        <button onclick="triggerRecovery()" class="glass px-4 py-1.5 rounded-full border-green-500/50 text-[10px] mono text-green-500 cursor-pointer hover:bg-green-500/20">🛡️ RESTORE_STABLE</button>
                    </div>
                </div>
            </div>
            <div class="flex gap-6 items-center">
                <!-- Inline Action Buttons -->
                <div class="flex gap-3 bg-[#0d152a] p-2 rounded-full border border-cyan-500/20 shadow-[0_4px_20px_rgba(0,0,0,0.5)]">
                    <button onclick="openSimulator()" 
                        class="px-5 py-2.5 rounded-[20px] bg-[#7F77DD]/20 text-white text-xs font-bold border border-[#7F77DD]/50 hover:bg-[#7F77DD]/40 hover:-translate-y-0.5 transition-all shadow-lg text-nowrap">
                        What-If Simulator
                    </button>
                    <button onclick="toggleAR()" id="ar-btn"
                        class="px-5 py-2.5 rounded-[20px] bg-red-500/20 text-white text-xs font-bold border border-red-500/50 hover:bg-red-500/40 hover:-translate-y-0.5 transition-all shadow-lg text-nowrap">
                        Live AR View
                    </button>
                    <button onclick="openOraclePanel()"
                        class="px-5 py-2.5 rounded-[20px] bg-[#00f3ff]/20 text-white text-xs font-bold border border-[#00f3ff]/50 hover:bg-[#00f3ff]/40 hover:-translate-y-0.5 transition-all shadow-lg text-nowrap">
                        Open Oracle
                    </button>
                </div>
                
                <div class="glass p-5 rounded-2xl text-right"><p class="mono text-gray-500">FREQ</p><p id="hz" class="text-2xl font-bold text-cyan-400">-- Hz</p></div>
                <div class="glass p-5 rounded-2xl text-right border-r-4 border-green-500"><p class="mono text-gray-500">SAVINGS</p><p id="cash" class="text-2xl font-bold text-green-400">₹ 0</p></div>
            </div>
        </div>

        <div class="mt-auto flex justify-between items-end pointer-events-auto">
            <div class="w-full max-w-lg">
                <div class="glass p-8 rounded-[2rem] border-t-2 border-cyan-500/40">
                    <p class="text-[11px] font-bold text-cyan-500 mb-2 uppercase tracking-widest italic">Explainability Oracle</p>
                    <p id="oracle" class="text-xl font-medium italic text-gray-200">"Syncing models..."</p>
                </div>
                <div class="glass p-5 rounded-2xl mt-5 border-l-2 border-cyan-500/30 h-32 overflow-hidden">
                    <div id="brain-feed" class="mono text-gray-400 space-y-1 opacity-80"></div>
                </div>
            </div>
            <div class="text-right">
                <p class="mono text-gray-500 text-[10px]">RISK INDEX</p>
                <p id="risk" class="text-[10rem] font-black italic leading-none">00<span class="text-4xl text-cyan-500">%</span></p>
            </div>
        </div>
    </main>

    <div id="canvas" class="fixed inset-0 z-0"></div>

    <!-- ── OUTAGE ORACLE AUNTIE PANEL ── -->
    <div id="oracle-panel" style="
      position:fixed;bottom:24px;right:24px;
      z-index:400;background:rgba(13,13,26,0.95);border-radius:16px;
      padding:16px 20px;width:90%;max-width:480px;
      border:1px solid rgba(127,119,221,0.4);
      box-shadow:0 0 24px rgba(127,119,221,0.2);display:block;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
        <span style="font-size:11px;font-weight:700;color:#a78bfa;letter-spacing:0.1em;">🔮 OUTAGE ORACLE</span>
        <span onclick="document.getElementById('oracle-panel').style.display='none'"
          style="cursor:pointer;color:#666;font-size:18px;">&times;</span>
      </div>
      <p id="oracle-auntie-text" style="font-size:13px;color:#e2e8f0;line-height:1.6;font-style:italic;">
        "Syncing with grid da..."
      </p>
      <div id="oracle-alert-badge" style="margin-top:10px;padding:6px 12px;border-radius:6px;
        font-size:11px;font-weight:700;background:rgba(127,119,221,0.15);
        color:#a78bfa;display:inline-block;"></div>
      <div style="display:flex;gap:8px;margin-top:12px;">
        <select id="oracle-persona" onchange="handleOracleStyleChange()" style="flex:1;background:#111827;border:1px solid #334155;border-radius:8px;color:#e2e8f0;font-size:11px;padding:8px;">
          <option value="casual" selected>Casual Mode</option>
          <option value="formal">Formal Mode</option>
        </select>
        <select id="oracle-language" onchange="handleOracleStyleChange()" style="flex:1;background:#111827;border:1px solid #334155;border-radius:8px;color:#e2e8f0;font-size:11px;padding:8px;">
          <option value="Tamil" selected>Tamil</option>
          <option value="Hindi">Hindi</option>
          <option value="English">English</option>
        </select>
      </div>
      <div style="display:flex;gap:8px;margin-top:12px;">
        <button onclick="speakOracleLine()" style="flex:1;background:#7F77DD;border:none;border-radius:8px;color:white;font-size:11px;font-weight:700;padding:8px 10px;cursor:pointer;">
          🔊 Speak
        </button>
        <button onclick="startVoiceCompanion()" id="voice-agent-btn" style="flex:1;background:#111827;border:1px solid #334155;border-radius:8px;color:#cbd5e1;font-size:11px;font-weight:700;padding:8px 10px;cursor:pointer;">
          🎙 Ask Oracle
        </button>
      </div>
      <p id="voice-agent-status" style="margin-top:8px;font-size:11px;color:#94a3b8;">Voice companion standby.</p>
    </div>

    <!-- ── WHAT-IF SIMULATOR MODAL ── -->
    <div id="simulator" style="
      position:fixed;top:0;left:0;width:100%;height:100%;
      background:rgba(0,0,0,0.85);z-index:2000;display:none;
      align-items:center;justify-content:center;">
      <div style="background:#13132b;border-radius:16px;padding:24px;
        width:90%;max-width:500px;border:1px solid #2a2a4a;
        box-shadow:0 0 40px rgba(127,119,221,0.3);">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;">
          <h2 style="color:#a78bfa;font-size:16px;font-weight:700;">What-If Outage Simulator</h2>
          <span onclick="document.getElementById('simulator').style.display='none'"
            style="cursor:pointer;color:#666;font-size:22px;">&times;</span>
        </div>

        <div style="margin-bottom:16px;">
          <label style="font-size:11px;color:#aaa;text-transform:uppercase;letter-spacing:0.05em;">Time of outage</label>
          <input type="range" min="0" max="23" value="19" id="sim-hour"
            oninput="runSim()" style="width:100%;margin:6px 0;accent-color:#7F77DD;">
          <span id="sim-hour-label" style="font-size:12px;color:#a78bfa;font-weight:600;">7:00 PM</span>
        </div>

        <div style="margin-bottom:16px;">
          <label style="font-size:11px;color:#aaa;text-transform:uppercase;letter-spacing:0.05em;">Rain intensity</label>
          <input type="range" min="0" max="100" value="50" id="sim-rain"
            oninput="runSim()" style="width:100%;margin:6px 0;accent-color:#7F77DD;">
          <span id="sim-rain-label" style="font-size:12px;color:#a78bfa;font-weight:600;">Medium rain</span>
        </div>

        <div style="margin-bottom:16px;">
          <label style="font-size:11px;color:#aaa;text-transform:uppercase;letter-spacing:0.05em;">Battery / Inverter capacity (%)</label>
          <input type="range" min="0" max="100" value="70" id="sim-battery"
            oninput="runSim()" style="width:100%;margin:6px 0;accent-color:#7F77DD;">
          <span id="sim-battery-label" style="font-size:12px;color:#a78bfa;font-weight:600;">70%</span>
        </div>

        <div id="sim-results" style="margin-top:16px;">
          <div style="font-size:11px;color:#666;margin-bottom:8px;text-transform:uppercase;letter-spacing:0.05em;">Appliance survival timeline:</div>
          <div id="appliance-list"></div>
          <div id="sim-summary" style="margin-top:12px;padding:10px;
            background:#0d0d1a;border-radius:8px;font-size:12px;
            color:#ccc;line-height:1.7;border:1px solid #1a1a2e;"></div>
        </div>

        <button onclick="generateStoryCard()" style="
          width:100%;margin-top:16px;padding:12px;
          background:#7F77DD;border:none;border-radius:8px;
          color:white;font-size:13px;font-weight:700;cursor:pointer;
          box-shadow:0 0 16px rgba(127,119,221,0.4);">
          Generate Shareable Story Card
        </button>
      </div>
    </div>

    <!-- Hidden canvas for story card PNG -->
    <canvas id="story-canvas" width="600" height="400" style="display:none;"></canvas>

    <!-- ── AR VIEW OVERLAY ── -->
    <div id="ar-view" style="display:none;position:fixed;
      top:0;left:0;width:100%;height:100%;z-index:1500;">
      <video id="cam" autoplay playsinline
        style="width:100%;height:100%;object-fit:cover;"></video>
      <div style="position:absolute;top:0;left:0;width:100%;height:100%;
        background:rgba(239,68,68,0.15);pointer-events:none;">
        <!-- Top zone label -->
        <div style="position:absolute;top:60px;left:50%;transform:translateX(-50%);
          background:rgba(0,0,0,0.8);padding:12px 24px;border-radius:12px;
          text-align:center;border:2px solid #ef4444;">
          <div style="font-size:22px;font-weight:900;color:#ef4444;">⚠ HIGH RISK ZONE</div>
          <div style="font-size:13px;color:#ccc;margin-top:4px;" id="ar-risk-label">78% outage probability</div>
          <div style="font-size:11px;color:#aaa;margin-top:2px;">Next 6 hours · TNEB Grid</div>
        </div>
        <!-- Corner HUD elements -->
        <div style="position:absolute;top:16px;left:16px;font-family:monospace;
          font-size:11px;color:#22d3ee;background:rgba(0,0,0,0.6);padding:6px 10px;border-radius:6px;">
          📡 GridOS AR · LIVE
        </div>
        <div style="position:absolute;bottom:80px;left:50%;transform:translateX(-50%);
          background:rgba(0,0,0,0.7);padding:8px 16px;border-radius:8px;
          font-size:12px;color:#fbbf24;font-weight:700;">
          Charge inverter now · Phase imbalance detected
        </div>
      </div>
      <button onclick="toggleAR()" style="position:absolute;bottom:24px;left:50%;
        transform:translateX(-50%);background:#ef4444;border:none;border-radius:8px;
        color:white;font-size:13px;font-weight:700;padding:12px 32px;cursor:pointer;z-index:10;">
        ✕ Close AR View
      </button>
    </div>

    <script>
        let scene, camera, renderer, buildings = [], isFaultActive = false;
        let currentRisk = 50;
        let currentOracleSpeech = '';
        let selectedOraclePersona = 'casual';
        let selectedOracleLanguage = 'Tamil';
        let cachedVoices = [];
        let voiceInitAttempted = false;
        const voiceState = {
            speaking: false,
            listening: false,
            requesting: false,
            recognition: null,
            currentUtterance: null,
            lastSpeakAt: 0,
            lastListenAt: 0
        };

        function addBrainLog(msg) {
            const feed = document.getElementById('brain-feed');
            const log = document.createElement('p');
            log.innerHTML = `>> ${msg}`;
            feed.prepend(log);
            if(feed.children.length > 5) feed.lastChild.remove();
        }

        function setVoiceStatus(msg) {
            const status = document.getElementById('voice-agent-status');
            if (status) status.textContent = msg;
        }

        function supportsSpeechSynthesis() {
            return !!window.speechSynthesis && !!window.SpeechSynthesisUtterance;
        }

        function supportsSpeechRecognition() {
            return !!(window.SpeechRecognition || window.webkitSpeechRecognition);
        }

        function getLocaleFromLanguage(language) {
            if (language === 'Tamil') return 'ta-IN';
            if (language === 'Hindi') return 'hi-IN';
            return 'en-IN';
        }

        function setVoiceStage(stage, detail = '') {
            const messages = {
                loading: 'Loading voices...',
                ready: 'Voice companion ready.',
                listening: 'Listening... say your command.',
                heard: 'Heard your command.',
                thinking: 'Processing your request...',
                speaking: 'Speaking now...',
                error: 'Voice action failed.',
                standby: 'Voice companion standby.'
            };
            const base = messages[stage] || messages.standby;
            setVoiceStatus(detail ? `${base} ${detail}` : base);
        }

        function refreshVoices() {
            if (!supportsSpeechSynthesis()) return [];
            try {
                cachedVoices = window.speechSynthesis.getVoices() || [];
            } catch (e) {
                cachedVoices = [];
            }
            return cachedVoices;
        }

        function initVoiceSupport() {
            if (voiceInitAttempted) return;
            voiceInitAttempted = true;
            if (!supportsSpeechSynthesis()) {
                setVoiceStatus('Speech output not supported in this browser.');
                return;
            }
            setVoiceStage('loading');
            refreshVoices();
            window.speechSynthesis.onvoiceschanged = () => {
                refreshVoices();
                setVoiceStage(cachedVoices.length ? 'ready' : 'loading');
            };
            setTimeout(() => {
                refreshVoices();
                setVoiceStage(cachedVoices.length ? 'ready' : 'loading', cachedVoices.length ? '' : 'Still waiting on browser voices...');
            }, 800);
            setVoiceStage(cachedVoices.length ? 'ready' : 'loading');
        }

        function triggerFault() { isFaultActive = true; addBrainLog("FAULT DETECTED"); document.getElementById('risk').classList.add('neon-text'); sync(); }
        function triggerRecovery() { isFaultActive = false; addBrainLog("STABILITY RESTORED"); document.getElementById('risk').classList.remove('neon-text'); sync(); }
        function openOraclePanel() {
            document.getElementById('oracle-panel').style.display = 'block';
            if (!voiceInitAttempted) initVoiceSupport();
            if (!supportsSpeechSynthesis()) setVoiceStatus('Speech output not supported in this browser.');
        }
        window.addEventListener('keydown', (event) => {
            if (event.key && event.key.toLowerCase() === 'o') openOraclePanel();
        });

        function ignite() {
            document.getElementById('boot').style.opacity = '0';
            setTimeout(() => document.getElementById('boot').remove(), 1000);
            init3D();
            initVoiceSupport();
            sync();
            setInterval(sync, 4000);
        }

        function init3D() {
            scene = new THREE.Scene();
            camera = new THREE.PerspectiveCamera(60, window.innerWidth/window.innerHeight, 1, 1000);
            renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
            renderer.setSize(window.innerWidth, window.innerHeight);
            document.getElementById('canvas').appendChild(renderer.domElement);
            scene.add(new THREE.AmbientLight(0xffffff, 0.3));
            for(let i=0; i<60; i++) {
                const h = Math.random() * 8 + 2;
                const b = new THREE.Mesh(new THREE.BoxGeometry(1.5, h, 1.5), new THREE.MeshPhongMaterial({ color: 0x010814, emissive: 0x00f3ff, emissiveIntensity: 0.1 }));
                b.position.set((Math.random()-0.5)*70, h/2 - 2, (Math.random()-0.5)*70);
                scene.add(b); buildings.push(b);
            }
            camera.position.set(35, 20, 35); camera.lookAt(0, 0, 0);
            function animate() { requestAnimationFrame(animate); scene.rotation.y += 0.001; renderer.render(scene, camera); }
            animate();
        }

        async function sync() {
            try {
                const r = await fetch('/api/v2/metrics');
                let d = await r.json();
                if(isFaultActive) { 
                    d.risk = 94.2; 
                    d.hz = 48.15; 
                    d.oracle = "ALARM: Grid collapse imminent. Triggering solar diversion."; 
                    d.savings = "₹ 12.45";
                    document.getElementById('cash').classList.remove('text-green-400');
                    document.getElementById('cash').classList.add('text-red-500');
                } else {
                    document.getElementById('cash').classList.remove('text-red-500');
                    document.getElementById('cash').classList.add('text-green-400');
                }
                currentRisk = Math.floor(d.risk);
                document.getElementById('hz').innerText = d.hz + " Hz";
                document.getElementById('risk').innerHTML = currentRisk + '<span class="text-4xl text-cyan-500">%</span>';
                document.getElementById('cash').innerText = d.savings;
                document.getElementById('oracle').innerText = '"' + d.oracle + '"';
                addBrainLog("Processing Ensemble Weights...");
                buildings.forEach(b => {
                    b.material.emissive.setHex(d.risk > 40 ? 0xff0055 : 0x00f3ff);
                    b.material.emissiveIntensity = d.risk > 40 ? 0.7 : 0.1;
                });
                // Auto-fetch Outage Oracle auntie if risk is high
                if(currentRisk >= 40) fetchOracle(currentRisk);
            } catch(e) {}
        }

        // ── OUTAGE ORACLE ──
        function handleOracleStyleChange() {
            selectedOraclePersona = document.getElementById('oracle-persona')?.value || 'casual';
            selectedOracleLanguage = document.getElementById('oracle-language')?.value || 'Tamil';
            document.getElementById('voice-agent-status').textContent =
                `Style set: ${selectedOracleLanguage} / ${selectedOraclePersona}`;
            if (currentRisk >= 30) fetchOracle(currentRisk);
        }

        async function fetchOracle(risk) {
            try {
                setVoiceStage('thinking');
                const res = await fetch('/api/v2/oracle/respond', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        name: 'Akshata',
                        risk: risk,
                        battery_pct: parseInt(document.getElementById('sim-battery')?.value || '70'),
                        language: selectedOracleLanguage,
                        persona: selectedOraclePersona
                    })
                });
                if (!res.ok) throw new Error('Oracle response failed');
                const data = await res.json();
                currentOracleSpeech = data.speech || '';
                document.getElementById('oracle-auntie-text').innerText = data.speech;
                document.getElementById('oracle-alert-badge').innerText = `Urgency: ${data.urgency.toUpperCase()}`;
                document.getElementById('oracle-panel').style.display = 'block';
                setVoiceStage('ready');
            } catch (e) {
                setVoiceStage('error', 'Could not refresh Oracle advice.');
            }
        }

        function pickVoiceForLocale(locale) {
            const voices = cachedVoices.length ? cachedVoices : refreshVoices();
            const normalized = (locale || 'English').toLowerCase();
            let target = 'en-IN';
            if (normalized === 'tamil') target = 'ta-IN';
            if (normalized === 'hindi') target = 'hi-IN';
            return (
                voices.find(v => v.lang === target) ||
                voices.find(v => v.lang?.startsWith(target.split('-')[0])) ||
                voices.find(v => v.lang?.startsWith('en-')) ||
                voices[0] ||
                null
            );
        }

        function resetVoiceState(reason = 'standby') {
            voiceState.speaking = false;
            voiceState.listening = false;
            voiceState.requesting = false;
            voiceState.currentUtterance = null;
            if (voiceState.recognition) {
                try { voiceState.recognition.onresult = null; } catch (e) {}
                try { voiceState.recognition.onerror = null; } catch (e) {}
                try { voiceState.recognition.onend = null; } catch (e) {}
                try { voiceState.recognition.stop(); } catch (e) {}
                voiceState.recognition = null;
            }
            if (reason === 'error') setVoiceStage('error');
            if (reason === 'standby') setVoiceStage('standby');
        }

        async function speakOracleLine(text, locale = selectedOracleLanguage, persona = selectedOraclePersona) {
            const speechText = text || currentOracleSpeech || document.getElementById('oracle-auntie-text').innerText;
            const now = Date.now();
            if (now - voiceState.lastSpeakAt < 500) return;
            voiceState.lastSpeakAt = now;
            if (!supportsSpeechSynthesis()) {
                setVoiceStatus('Speech output not supported in this browser.');
                return;
            }
            if (!speechText || !speechText.trim()) {
                setVoiceStatus('Nothing to speak yet.');
                return;
            }
            if (voiceState.speaking) {
                setVoiceStatus('Already speaking. Please wait...');
                return;
            }
            setVoiceStage('loading');
            if (!cachedVoices.length) {
                await new Promise((resolve) => setTimeout(resolve, 250));
                refreshVoices();
            }
            if (voiceState.listening && voiceState.recognition) {
                try { voiceState.recognition.abort(); } catch (e) {}
            }
            voiceState.speaking = true;
            window.speechSynthesis.cancel();
            const utter = new SpeechSynthesisUtterance(speechText);
            const voice = pickVoiceForLocale(locale);
            if (voice) utter.voice = voice;
            utter.pitch = persona === 'casual' ? 1.1 : 1.0;
            utter.rate = persona === 'casual' ? 0.98 : 1.02;
            utter.volume = 1;
            utter.onstart = () => setVoiceStage('speaking', `Locale: ${voice?.lang || getLocaleFromLanguage(locale)}.`);
            utter.onend = () => {
                voiceState.speaking = false;
                setVoiceStage('standby');
            };
            utter.onerror = () => {
                voiceState.speaking = false;
                setVoiceStage('error', 'Audio playback failed. Check browser volume and autoplay permissions.');
            };
            voiceState.currentUtterance = utter;
            try {
                window.speechSynthesis.speak(utter);
            } catch (e) {
                voiceState.speaking = false;
                setVoiceStage('error', 'Speech engine failed to start.');
            }
        }

        async function startVoiceCompanion() {
            const status = document.getElementById('voice-agent-status');
            const btn = document.getElementById('voice-agent-btn');
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            const now = Date.now();
            if (now - voiceState.lastListenAt < 800) return;
            voiceState.lastListenAt = now;
            if (!supportsSpeechRecognition()) {
                status.textContent = 'Voice input not supported in this browser.';
                return;
            }
            if (voiceState.listening || voiceState.requesting) {
                status.textContent = 'Voice companion is busy. Please wait...';
                return;
            }
            if (voiceState.speaking) {
                window.speechSynthesis.cancel();
                voiceState.speaking = false;
            }
            const recog = new SpeechRecognition();
            recog.lang = getLocaleFromLanguage(selectedOracleLanguage);
            recog.interimResults = false;
            recog.maxAlternatives = 1;
            recog.continuous = false;
            voiceState.listening = true;
            voiceState.recognition = recog;
            btn.disabled = true;
            setVoiceStage('listening', 'Try "set inverter to critical loads".');
            try {
                recog.start();
            } catch (e) {
                resetVoiceState('error');
                status.textContent = 'Microphone could not start. Allow mic permission and retry.';
                btn.disabled = false;
                return;
            }

            recog.onresult = async (event) => {
                const transcript = event.results?.[0]?.[0]?.transcript || '';
                voiceState.listening = false;
                if (!transcript.trim()) {
                    setVoiceStage('error', 'No speech detected. Please try again.');
                    btn.disabled = false;
                    return;
                }
                setVoiceStage('heard', `"${transcript}"`);
                voiceState.requesting = true;
                try {
                    setVoiceStage('thinking');
                    const res = await fetch('/api/v2/oracle/companion', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            transcript: transcript,
                            name: 'Akshata',
                            risk: currentRisk,
                            battery_pct: parseInt(document.getElementById('sim-battery')?.value || '70'),
                            language: selectedOracleLanguage,
                            persona: selectedOraclePersona
                        })
                    });
                    if (!res.ok) throw new Error('Companion response failed');
                    const data = await res.json();
                    currentOracleSpeech = data.speech || '';
                    document.getElementById('oracle-auntie-text').innerText = currentOracleSpeech;
                    document.getElementById('oracle-alert-badge').innerText = `Urgency: ${(data.urgency || 'medium').toUpperCase()}`;
                    document.getElementById('oracle-panel').style.display = 'block';
                    status.textContent = data.actions?.length
                        ? `Applied ${data.actions.length} smart actions.`
                        : 'No device action requested.';
                    speakOracleLine(currentOracleSpeech, data.voice_locale || selectedOracleLanguage, selectedOraclePersona);
                } catch (e) {
                    status.textContent = 'Companion service unavailable.';
                } finally {
                    voiceState.requesting = false;
                    btn.disabled = false;
                }
            };

            recog.onerror = (event) => {
                voiceState.listening = false;
                const err = event?.error || 'unknown';
                if (err === 'not-allowed') status.textContent = 'Microphone permission denied.';
                else if (err === 'no-speech') status.textContent = 'No speech heard. Try again.';
                else status.textContent = 'Could not capture voice. Try again.';
                btn.disabled = false;
            };

            recog.onend = () => {
                voiceState.listening = false;
                voiceState.recognition = null;
                btn.disabled = false;
                if (!voiceState.requesting && !voiceState.speaking) setVoiceStage('standby');
            };
        }

        // ── WHAT-IF SIMULATOR ──
        const appliances = [
            { name: "WiFi Router",     watts: 10   },
            { name: "Phone Charger",   watts: 20   },
            { name: "LED Lights",      watts: 40   },
            { name: "Ceiling Fan",     watts: 75   },
            { name: "Refrigerator",    watts: 150  },
            { name: "Washing Machine", watts: 500  },
            { name: "Air Conditioner", watts: 1500 },
            { name: "Geyser",          watts: 2000 },
        ];

        function openSimulator() {
            document.getElementById('simulator').style.display = 'flex';
            runSim();
        }

        async function runSim() {
            const hour    = parseInt(document.getElementById('sim-hour').value);
            const rain    = parseInt(document.getElementById('sim-rain').value);
            const battery = parseInt(document.getElementById('sim-battery').value);
            const hours   = ['12AM','1AM','2AM','3AM','4AM','5AM','6AM','7AM',
                             '8AM','9AM','10AM','11AM','12PM','1PM','2PM','3PM',
                             '4PM','5PM','6PM','7PM','8PM','9PM','10PM','11PM'];

            document.getElementById('sim-hour-label').textContent = hours[hour];
            document.getElementById('sim-rain-label').textContent =
                rain < 30 ? 'Light rain' : rain < 70 ? 'Medium rain' : 'Heavy rain';
            document.getElementById('sim-battery-label').textContent = battery + '%';

            const list    = document.getElementById('appliance-list');
            list.innerHTML = '';
            
            // Map rain intensity to predicted outage duration
            const duration = rain < 30 ? 2 : rain < 70 ? 4 : 8;

            try {
                const res = await fetch('/api/v2/inverter/quick-check', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        capacity_kwh: 3.5,
                        charge_pct: battery,
                        appliances: ["router", "phone_charging", "lights", "fan", "fridge", "washing_machine", "ac", "geyser"],
                        outage_duration_hours: duration
                    })
                });
                const sim = await res.json();
                
                // Render Kept
                sim.kept.forEach(app => {
                    list.innerHTML += `
                      <div style="display:flex;justify-content:space-between;align-items:center;
                        padding:6px 0;border-bottom:1px solid #1a1a2e;">
                        <span style="font-size:12px;color:#ccc;text-transform:capitalize;">${app.replace('_', ' ')}</span>
                        <span style="font-size:12px;color:#22c55e;font-weight:700;">Kept Running</span>
                      </div>`;
                });

                // Render Cut
                sim.cut.forEach(app => {
                    list.innerHTML += `
                      <div style="display:flex;justify-content:space-between;align-items:center;
                        padding:6px 0;border-bottom:1px solid #1a1a2e;">
                        <span style="font-size:12px;color:#ccc;text-transform:capitalize;opacity:0.6;">${app.replace('_', ' ')}</span>
                        <span style="font-size:12px;color:#ef4444;font-weight:700;">Load Shedded</span>
                      </div>`;
                });

                const rainLabel = rain < 30 ? 'light' : rain < 70 ? 'medium' : 'heavy';
                const statColor = sim.will_survive ? '#22c55e' : '#fbbf24';
                
                let intelligenceCards = '';
                
                if (sim.precooling && sim.precooling.strategy === 'pre_cool') {
                    intelligenceCards += `
                        <div style="margin-top:10px; padding:12px; background:rgba(34,197,94,0.1); border:1px solid rgba(34,197,94,0.3); border-radius:12px;">
                            <span style="color:#22c55e;font-weight:700;font-size:12px;">PRE-COOLING STRATEGY</span><br>
                            <span style="font-size:12px;color:#cbd5e1;">${sim.precooling.instructions[0]}</span><br>
                            <span style="font-size:12px;color:#a78bfa;">Saves ${sim.precooling.energy_saved_kwh} kWh from your battery!</span>
                        </div>`;
                }

                if (sim.health_warnings && sim.health_warnings.length > 0) {
                    intelligenceCards += `
                        <div style="margin-top:10px; padding:12px; background:rgba(251,191,36,0.1); border:1px solid rgba(251,191,36,0.3); border-radius:12px;">
                            <span style="color:#fbbf24;font-weight:700;font-size:12px;">BATTERY HEALTH WARNING</span><br>
                            <span style="font-size:12px;color:#cbd5e1;">${sim.health_warnings[0]}</span>
                        </div>`;
                }
                
                document.getElementById('sim-summary').innerHTML =
                    `<span style="color:#a78bfa;font-weight:700;">Inverter Intelligence applied:</span> 
                     Given a <b style="color:#fff">${duration}hr</b> outage from <b style="color:#fff">${rainLabel} rain</b>, 
                     your <b style="color:#fff">3.5kWh</b> battery at <b style="color:#fff">${battery}%</b> will 
                     <span style="color:${statColor};font-weight:700;">${sim.will_survive ? 'survive' : 'struggle'}</span> 
                     (Total survival: ${sim.survival_hours.toFixed(1)} hrs).
                     ${intelligenceCards}`;
            } catch (e) {
                document.getElementById('sim-summary').innerText = 'Intelligence service unavailable.';
            }
        }

        async function generateStoryCard() {
            const canvas  = document.getElementById('story-canvas');
            const ctx     = canvas.getContext('2d');
            const battery = document.getElementById('sim-battery').value;
            const hour    = parseInt(document.getElementById('sim-hour').value);
            const rain    = parseInt(document.getElementById('sim-rain').value);
            const hours   = ['12AM','1AM','2AM','3AM','4AM','5AM','6AM','7AM',
                             '8AM','9AM','10AM','11AM','12PM','1PM','2PM','3PM',
                             '4PM','5PM','6PM','7PM','8PM','9PM','10PM','11PM'];
            let storyLine = "My fridge survived. My AC did not. That's GridOS.";

            try {
                const response = await fetch('/api/v2/outage-story', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        outage_hour: hour,
                        rain_intensity: rain,
                        battery_pct: parseInt(battery)
                    })
                });
                const payload = await response.json();
                storyLine = payload?.story?.hook || storyLine;
            } catch (e) {}

            ctx.fillStyle = '#0d0d1a';
            ctx.fillRect(0, 0, 600, 400);
            ctx.fillStyle = '#7F77DD';
            ctx.fillRect(0, 0, 600, 6);
            ctx.fillStyle = '#a78bfa';
            ctx.font = 'bold 26px sans-serif';
            ctx.fillText('My Blackout Survival Report', 30, 58);
            ctx.fillStyle = '#555';
            ctx.font = '13px sans-serif';
            ctx.fillText('Powered by Error 203 — HACKTRAX 2.0', 30, 82);
            ctx.fillStyle = '#22c55e';
            ctx.font = 'bold 52px sans-serif';
            ctx.fillText(battery + '%', 30, 160);
            ctx.fillStyle = '#999';
            ctx.font = '13px sans-serif';
            ctx.fillText('Inverter charge', 30, 182);
            ctx.fillStyle = '#f97316';
            ctx.font = 'bold 52px sans-serif';
            ctx.fillText(hours[hour], 220, 160);
            ctx.fillStyle = '#999';
            ctx.font = '13px sans-serif';
            ctx.fillText('Outage time', 220, 182);
            ctx.fillStyle = '#ffffff';
            ctx.font = 'bold 18px sans-serif';
            ctx.fillText('AI predicted my outage before it happened!', 30, 240);
            ctx.fillStyle = '#aaa';
            ctx.font = '14px sans-serif';
            ctx.fillText(storyLine, 30, 266);
            ctx.fillText('Download Blackout Predictor — protect your home.', 30, 288);
            ctx.fillStyle = '#7F77DD';
            ctx.font = 'bold 13px sans-serif';
            ctx.fillText('#BlackoutPredictor #Error203 #HACKTRAX2', 30, 370);

            const link    = document.createElement('a');
            link.download = 'my-outage-story.png';
            link.href     = canvas.toDataURL();
            link.click();
        }

        // ── AR VIEW ──
        async function analyzeVisionFrame() {
            try {
                const response = await fetch('/api/v2/digital-twin/vision-analyze', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        scene_label: 'Live camera neighborhood',
                        brightness: Math.random() * 0.5 + 0.2,
                        cloud_cover: Math.random() * 0.8,
                        power_poles_visible: Math.floor(Math.random() * 5)
                    })
                });
                const payload = await response.json();
                const risk = payload?.analysis?.frame_analysis?.risk_from_vision ?? currentRisk;
                document.getElementById('ar-risk-label').textContent =
                    `${Math.round(risk)}% outage probability (vision + weather)`;
            } catch (e) {
                document.getElementById('ar-risk-label').textContent =
                    currentRisk + '% outage probability';
            }
        }

        function toggleAR() {
            const view = document.getElementById('ar-view');
            const btn  = document.getElementById('ar-btn');
            if(view.style.display === 'none') {
                navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } })
                  .then(stream => {
                      document.getElementById('cam').srcObject = stream;
                      analyzeVisionFrame();
                      view.style.display = 'block';
                      btn.textContent = '✕ Close AR';
                  })
                  .catch(() => alert('Allow camera access to use AR view'));
            } else {
                view.style.display = 'none';
                btn.textContent = '📷 Live AR View';
                const cam = document.getElementById('cam');
                if(cam.srcObject) cam.srcObject.getTracks().forEach(t => t.stop());
            }
        }
    </script>
</body>
</html>
"""

if __name__ == '__main__':
    app.run(debug=True, port=5000)