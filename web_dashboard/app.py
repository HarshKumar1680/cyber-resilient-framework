from flask import Flask, render_template, jsonify
import json
import os

app = Flask(__name__)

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
    from flask import request
    data = request.json
    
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
    app.run(host="0.0.0.0", port=5000, debug=True)
