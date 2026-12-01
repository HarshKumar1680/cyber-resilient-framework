// DOM Elements
const simTimeEl = document.getElementById('sim-time-val');
const engineCore = document.getElementById('engine-core');
const coreStatus = document.getElementById('core-status');
const coreMessage = document.getElementById('core-message');
const autopilotStatus = document.getElementById('autopilot-status');
const logContainer = document.getElementById('log-container');

// Helper to send commands via POST to /api/command
async function sendCommand(sensor, action, value) {
    try {
        await fetch('/api/command', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ sensor, action, value })
        });
        addLog(`Sent command: [${sensor.toUpperCase()}] ${action} = ${value}`);
    } catch (e) {
        console.error("Error sending command:", e);
        addLog(`Error sending command to ${sensor}`, true);
    }
}

function addLog(msg, isError=false) {
    const p = document.createElement('p');
    p.className = 'log-entry';
    if(isError) p.style.color = '#ff2a2a';
    p.textContent = `> ${msg}`;
    logContainer.appendChild(p);
    logContainer.scrollTop = logContainer.scrollHeight;
}

async function fetchState() {
    try {
        const response = await fetch('/api/state');
        const state = await response.json();
        updateDashboard(state);
    } catch (error) {
        console.error("Error fetching state:", error);
    }
}

function updateBadge(sensorId, active, mode) {
    const badge = document.getElementById(`badge-${sensorId}`);
    if(!badge) return;
    if(active) {
        badge.className = 'sensor-badge compromised';
        badge.textContent = `${sensorId.toUpperCase()}: COMPROMISED (${mode})`;
    } else {
        badge.className = 'sensor-badge';
        badge.textContent = `${sensorId.toUpperCase()}: SECURE`;
    }
}

function updateDashboard(state) {
    if(!state.sim_time) return;
    simTimeEl.textContent = state.sim_time.toFixed(2) + 's';

    // Update Badges & GPS Telemetry
    if(state.gps) {
        updateBadge('gps', state.gps.active, state.gps.mode);
        
        // Calculate rough distance in meters (1 deg lat ~ 111km)
        const latDiff = (state.gps.spoofed_lat - state.gps.real_lat) * 111320;
        const lonDiff = (state.gps.spoofed_lon - state.gps.real_lon) * 111320 * Math.cos(state.gps.real_lat * (Math.PI/180));
        const errorMeters = Math.sqrt(latDiff*latDiff + lonDiff*lonDiff);

        const truthEl = document.getElementById('gps-truth');
        const realEl = document.getElementById('gps-real');
        const latVal = state.gps.real_lat.toFixed(6) + ', ' + state.gps.real_lon.toFixed(6);
        if(truthEl) truthEl.textContent = latVal;
        if(realEl) realEl.innerText = latVal;

        const readingEl = document.getElementById('gps-reading');
        const spoofedEl = document.getElementById('gps-spoofed');
        const spoofVal = state.gps.spoofed_lat.toFixed(6) + ', ' + state.gps.spoofed_lon.toFixed(6);
        if(readingEl) readingEl.textContent = spoofVal;
        if(spoofedEl) spoofedEl.innerText = spoofVal;

        const errorEl = document.getElementById('gps-error');
        const deviationEl = document.getElementById('gps-deviation');
        
        let distance = errorMeters;
        if(state.gps.real_lat !== undefined) {
            // Very basic haversine approx in meters for dashboard display
            const R = 6371e3; // metres
            const lat1 = state.gps.real_lat * Math.PI/180;
            const lat2 = state.gps.spoofed_lat * Math.PI/180;
            const deltaLat = (state.gps.spoofed_lat - state.gps.real_lat) * Math.PI/180;
            const deltaLon = (state.gps.spoofed_lon - state.gps.real_lon) * Math.PI/180;

            const a = Math.sin(deltaLat/2) * Math.sin(deltaLat/2) +
                    Math.cos(lat1) * Math.cos(lat2) *
                    Math.sin(deltaLon/2) * Math.sin(deltaLon/2);
            const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
            distance = R * c;
        }

        if(errorEl) errorEl.textContent = `${distance.toFixed(2)}m`;
        if(deviationEl) deviationEl.innerText = `${distance.toFixed(2)}m`;
        
        if (distance > 5.0) {
            if(readingEl) readingEl.style.color = 'var(--color-danger)';
            if(spoofedEl) spoofedEl.style.color = 'var(--color-danger)';
        } else {
            if(readingEl) readingEl.style.color = '#fff';
            if(spoofedEl) spoofedEl.style.color = '#fff';
        }
    }
    
    if(state.lidar) updateBadge('lidar', state.lidar.active, state.lidar.mode);
    if(state.camera) updateBadge('camera', state.camera.active, state.camera.mode);
    
    // Low-Level Safety Subsystem (Radar/Ultrasonic)
    if(state.radar) {
        const radarDistEl = document.getElementById('radar-distance');
        const radarVelEl = document.getElementById('radar-velocity');
        if(radarDistEl && radarVelEl) {
            if(state.radar.distance) {
                radarDistEl.innerText = `${state.radar.distance.toFixed(1)} m`;
                radarDistEl.style.color = state.radar.distance < 15.0 ? "#ffcc00" : "#00ff00";
                
                let velStr = state.radar.velocity > 0 ? `+${state.radar.velocity.toFixed(1)}` : state.radar.velocity.toFixed(1);
                radarVelEl.innerText = `${velStr} km/h`;
                radarVelEl.style.color = state.radar.velocity < -5.0 ? "#ff4444" : "#ffffff";
            } else {
                radarDistEl.innerText = "CLEAR";
                radarDistEl.style.color = "#00ff00";
                radarVelEl.innerText = "N/A";
                radarVelEl.style.color = "#888888";
            }
        }
    }
    
    if(state.ultrasonic) {
        const badge = document.getElementById('ultrasonic-badge');
        if(badge) {
            if(state.ultrasonic.warning) {
                badge.innerText = `PROXIMITY WARNING (${state.ultrasonic.distance.toFixed(1)}m)`;
                badge.style.background = "#ffcc00"; // Yellow background
                badge.style.color = "#000000";      // Black text
            } else {
                badge.innerText = "CLEAR";
                badge.style.background = "#00ff00"; // Green background
                badge.style.color = "#000000";      // Black text
            }
        }
    }

    // IMU is always secure in this framework (Anchor of Trust)
    if(state.imu) {
        const imuBadge = document.getElementById('badge-imu');
        if (imuBadge) {
            imuBadge.innerHTML = `IMU: ANCHOR<br><span style="font-size:0.6rem; color:#fff">G-Force: ${(Math.abs(state.imu.accel_x)/9.8).toFixed(2)}G</span>`;
        }
    }

    // Update Resilience Engine Core
    const status = state.resilience_engine.status;
    coreStatus.textContent = status;
    coreMessage.textContent = state.resilience_engine.message;

    engineCore.classList.remove('anomaly', 'critical');
    if (status !== "SAFE") {
        if (status.includes("CRITICAL")) {
            engineCore.classList.add('critical');
        } else {
            engineCore.classList.add('anomaly');
        }
    }

    if (state.resilience_engine.autopilot_override) {
        autopilotStatus.innerHTML = `AUTOPILOT <span class="overridden">OVERRIDDEN (MRM)</span>`;
    } else {
        autopilotStatus.innerHTML = `AUTOPILOT <span class="engaged">ENGAGED</span>`;
    }
}

// Poll state every 100ms
setInterval(fetchState, 100);
