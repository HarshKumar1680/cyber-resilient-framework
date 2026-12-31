from flask import Flask, render_template, jsonify, request
import json
import os

app = Flask(__name__)

# The only commands the simulation understands
SPOOF_MODES = {
    "gps": {"offset", "drift", "noise"},
    "lidar": {"shift", "ghost", "blind"},
    "camera": {"blinding", "noise", "freeze"},
}
GPS_NUMBERS = {"lat_offset", "lon_offset", "drift", "noise"}

def is_valid_command(command):
    if not isinstance(command, dict) or command.get("sensor") not in SPOOF_MODES:
        return False
    sensor, action, value = command["sensor"], command.get("action"), command.get("value")
    if action == "toggle":
        return isinstance(value, bool)
    if action == "mode":
        return isinstance(value, str) and value in SPOOF_MODES[sensor]
    try:
        number = float(value)
    except (TypeError, ValueError):
        return False
    if action == "intensity":
        return 1 <= number <= 100
    return sensor == "gps" and action in GPS_NUMBERS and abs(number) <= 1

# Route to serve the main dashboard page
@app.route("/")
def index():
    return render_template("index.html")

# API endpoint to fetch the latest simulation state
@app.route("/api/state")
def get_state():
    state_file = os.path.join(os.path.dirname(__file__), "state.json")
    try:
        with open(state_file, "r") as f:
            state = json.load(f)
        return jsonify(state)
    except Exception as e:
        # If the simulation hasn't started or the file doesn't exist yet, return a safe default
        return jsonify({
            "tick": 0,
            "sim_time": 0.0,
            "gps": {"active": False, "mode": "NONE"},
            "lidar": {"active": False, "mode": "NONE", "points": 0},
            "camera": {"active": False, "mode": "NONE", "frame": 0},
            "resilience_engine": {"status": "AWAITING SIMULATION", "message": "START PHASE 4 SCRIPT", "autopilot_override": False}
        })

# API endpoint to send commands to the simulation
@app.route("/api/command", methods=["POST"])
def post_command():
    command = request.get_json(silent=True)
    if not is_valid_command(command):
        return jsonify({"status": "error", "message": "Unknown command"}), 400
    data = {key: command[key] for key in ("sensor", "action", "value")}

    cmd_file = os.path.join(os.path.dirname(__file__), "commands.json")
    
    # Read existing commands or create new list
    commands = []
    if os.path.exists(cmd_file):
        try:
            with open(cmd_file, "r") as f:
                commands = json.load(f)
        except Exception:
            commands = []
            
    commands.append(data)
    
    with open(cmd_file, "w") as f:
        json.dump(commands, f)
        
    return jsonify({"status": "success", "command_queued": data})

if __name__ == "__main__":
    print("Starting VSOC Dashboard on http://127.0.0.1:5000")
    # Run the server
    # Local only: this page controls the simulation and has no login
    app.run(host="127.0.0.1", port=5000)
