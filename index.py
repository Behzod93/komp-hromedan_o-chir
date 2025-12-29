from flask import Flask, render_template_string, request, jsonify
import os
import time

app = Flask(__name__)

# Taymer holatini saqlash uchun o'zgaruvchilar
shutdown_data = {
    "end_time": None,
    "active": False
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="uz">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Power Control O'chirish</title>
    <style>
        :root { --bg: #0f172a; --card: #1e293b; --accent: #38bdf8; --danger: #f43f5e; }
        body { font-family: 'Segoe UI', sans-serif; background: var(--bg); color: white; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .card { background: var(--card); padding: 2rem; border-radius: 20px; box-shadow: 0 20px 50px rgba(0,0,0,0.5); text-align: center; width: 350px; border: 1px solid #334155; }
        h2 { margin-bottom: 1.5rem; color: var(--accent); }
        .timer-display { font-size: 3rem; font-weight: bold; margin: 1.5rem 0; font-family: monospace; color: #94a3b8; }
        .timer-display.active { color: var(--danger); text-shadow: 0 0 15px rgba(244, 63, 94, 0.5); }
        input { background: #0f172a; border: 1px solid #334155; color: white; padding: 12px; border-radius: 10px; width: 80%; font-size: 1.2rem; text-align: center; margin-bottom: 1rem; }
        .btn-group { display: flex; gap: 10px; justify-content: center; }
        button { padding: 12px 20px; border: none; border-radius: 10px; cursor: pointer; font-weight: bold; transition: 0.3s; flex: 1; }
        .btn-start { background: var(--danger); color: white; }
        .btn-stop { background: #475569; color: white; }
        button:hover { opacity: 0.8; transform: translateY(-2px); }
        #status { margin-top: 1rem; font-size: 0.9rem; color: #64748b; }
    </style>
</head>
<body>
    <div class="card">
        <h2>Power Control</h2>
        <input type="number" id="minutes" placeholder="Minutni kiriting" value="60">
        <div id="timer" class="timer-display">00:00:00</div>
        <div class="btn-group">
            <button class="btn-start" onclick="startTimer()">Ishga tushirish</button>
            <button class="btn-stop" onclick="cancelTimer()">Bekor qilish</button>
        </div>
        <p id="status">Tizim tayyor</p>
    </div>

    <script>
        let interval;

        function updateDisplay() {
            fetch('/get_status')
                .then(res => res.json())
                .then(data => {
                    const timerEl = document.getElementById('timer');
                    const statusEl = document.getElementById('status');
                    
                    if (data.active) {
                        const remaining = Math.max(0, Math.floor(data.remaining));
                        const h = Math.floor(remaining / 3600).toString().padStart(2, '0');
                        const m = Math.floor((remaining % 3600) / 60).toString().padStart(2, '0');
                        const s = (remaining % 60).toString().padStart(2, '0');
                        
                        timerEl.innerText = `${h}:${m}:${s}`;
                        timerEl.classList.add('active');
                        statusEl.innerText = "Taymer ishlamoqda...";
                    } else {
                        timerEl.innerText = "00:00:00";
                        timerEl.classList.remove('active');
                        statusEl.innerText = "Kutish rejimida";
                    }
                });
        }

        function startTimer() {
            const mins = document.getElementById('minutes').value;
            fetch(`/start?min=${mins}`).then(() => updateDisplay());
        }

        function cancelTimer() {
            fetch('/cancel').then(() => updateDisplay());
        }

        // Har soniyada ekranni yangilab turish
        setInterval(updateDisplay, 1000);
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/get_status')
def get_status():
    remaining = 0
    if shutdown_data["active"] and shutdown_data["end_time"]:
        remaining = shutdown_data["end_time"] - time.time()
        if remaining <= 0:
            shutdown_data["active"] = False
    return jsonify({"active": shutdown_data["active"], "remaining": remaining})

@app.route('/start')
def start():
    minutes = request.args.get('min', type=int)
    if minutes:
        seconds = minutes * 60
        shutdown_data["end_time"] = time.time() + seconds
        shutdown_data["active"] = True
        
        if os.name == 'nt': os.system(f"shutdown /s /t {seconds}")
        else: os.system(f"sudo shutdown -h +{minutes}")
        return "Started"
    return "Error"

@app.route('/cancel')
def cancel():
    shutdown_data["active"] = False
    shutdown_data["end_time"] = None
    if os.name == 'nt': os.system("shutdown /a")
    else: os.system("sudo shutdown -c")
    return "Cancelled"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)