"""
Flask API Server for Lane Detection Direction Data
Arduino reads direction data from this API in real-time
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from collections import deque
import json
from datetime import datetime
import os
import logging

# Setup logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Store direction data stream
direction_queue = deque(maxlen=1000)  # Keep last 1000 frames
current_direction = {"direction": 0, "timestamp": None, "confidence": 0, "turn": "STRAIGHT"}
stream_active = False

# Request counter for debugging
request_count = 0

@app.before_request
def log_request():
    """Log all incoming requests"""
    global request_count
    request_count += 1
    logger.info(f"\n{'='*60}")
    logger.info(f"[REQUEST #{request_count}] {request.method} {request.path}")
    logger.info(f"Remote Addr: {request.remote_addr}")
    logger.info(f"User Agent: {request.user_agent}")
    if request.method == 'POST':
        logger.info(f"Content-Type: {request.content_type}")
        logger.info(f"Data: {request.get_json()}")
    logger.info(f"{'='*60}")

@app.route('/api/direction/latest', methods=['GET'])
def get_latest_direction():
    """
    Get the latest direction data
    Returns: {"direction": -1|0|1, "timestamp": "...", "confidence": 0-1}
    -1 = TURN LEFT
     0 = STRAIGHT
     1 = TURN RIGHT
    """
    logger.info(f"[GET] Latest direction: {current_direction}")
    return jsonify(current_direction)

@app.route('/api/direction/stream', methods=['GET'])
def get_direction_stream():
    """Get all queued direction data since last call"""
    data = list(direction_queue)
    direction_queue.clear()  # Clear after reading
    return jsonify({"frames": data, "count": len(data)})

@app.route('/api/direction/update', methods=['POST', 'OPTIONS'])
def update_direction():
    """
    Receive direction update from Streamlit app
    Body: {"turn_direction": "TURN LEFT|STRAIGHT|TURN RIGHT", "confidence": 0-1, "frame": 123}
    """
    logger.info("[POST] /api/direction/update called")
    
    try:
        # Handle CORS preflight
        if request.method == 'OPTIONS':
            logger.info("CORS preflight request")
            return jsonify({"status": "ok"}), 200
        
        data = request.get_json()
        logger.info(f"Received JSON: {data}")
        
        turn_direction = data.get('turn_direction', 'STRAIGHT')
        confidence = data.get('confidence', 0)
        frame_number = data.get('frame', 0)
        
        logger.info(f"Processing - Direction: {turn_direction}, Confidence: {confidence}, Frame: {frame_number}")
        
        # Convert direction to numeric format
        if 'LEFT' in turn_direction.upper():
            direction_code = -1
        elif 'RIGHT' in turn_direction.upper():
            direction_code = 1
        else:
            direction_code = 0
        
        # Create direction data
        direction_data = {
            "direction": direction_code,
            "turn": turn_direction,
            "confidence": confidence,
            "frame": frame_number,
            "timestamp": datetime.now().isoformat()
        }
        
        # Update current direction
        global current_direction
        current_direction = direction_data
        
        # Queue for streaming
        direction_queue.append(direction_data)
        
        logger.info(f"✅ Successfully updated direction: {direction_data}")
        
        response = {
            "status": "success",
            "direction_code": direction_code,
            "message": f"Direction updated: {turn_direction} ({direction_code})",
            "data": direction_data
        }
        logger.info(f"Sending response: {response}")
        
        return jsonify(response), 200
    
    except Exception as e:
        logger.error(f"❌ Error in update_direction: {str(e)}", exc_info=True)
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route('/api/stream/start', methods=['POST'])
def start_stream():
    """Start streaming mode"""
    global stream_active
    stream_active = True
    direction_queue.clear()
    return jsonify({"status": "streaming started"})

@app.route('/api/stream/stop', methods=['POST'])
def stop_stream():
    """Stop streaming mode"""
    global stream_active
    stream_active = False
    return jsonify({"status": "streaming stopped"})

@app.route('/api/stream/status', methods=['GET'])
def stream_status():
    """Get streaming status"""
    return jsonify({
        "active": stream_active,
        "queued_frames": len(direction_queue),
        "current_direction": current_direction
    })

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    logger.info("Health check")
    return jsonify({"status": "ok", "service": "Lane Detection Direction API"})

@app.route('/api/test', methods=['POST', 'GET'])
def test():
    """Test endpoint for debugging"""
    logger.info("Test endpoint called")
    
    if request.method == 'POST':
        data = request.get_json()
        logger.info(f"Test POST received: {data}")
        return jsonify({
            "status": "test_success",
            "received": data,
            "message": "Test POST worked!"
        }), 200
    else:
        return jsonify({
            "status": "test_ok",
            "message": "Test GET endpoint is working",
            "timestamp": datetime.now().isoformat()
        }), 200

@app.route('/', methods=['GET'])
def home():
    """API Documentation"""
    logger.info("Documentation requested")
    docs = {
        "service": "Lane Detection Direction API",
        "version": "1.0",
        "status": "running",
        "stats": {
            "total_requests": request_count,
            "current_direction": current_direction,
            "queued_frames": len(direction_queue),
            "stream_active": stream_active
        },
        "endpoints": {
            "GET /": "This documentation",
            "GET /api/health": "Health check",
            "GET /api/test": "Test endpoint",
            "POST /api/test": "Test POST endpoint",
            "GET /api/direction/latest": "Get latest direction (-1/0/1)",
            "GET /api/direction/stream": "Get all queued directions",
            "POST /api/direction/update": "Send direction from Streamlit",
            "GET /api/stream/status": "Get streaming status"
        },
        "direction_codes": {
            "-1": "TURN LEFT",
            "0": "STRAIGHT",
            "1": "TURN RIGHT"
        },
        "example_post": {
            "endpoint": "POST /api/direction/update",
            "body": {
                "turn_direction": "TURN LEFT",
                "confidence": 0.95,
                "frame": 42
            }
        }
    }
    return jsonify(docs)

if __name__ == '__main__':
    print("🚀 Lane Detection API Server starting...")
    print("📍 Server running on http://localhost:5000")
    print("📊 Documentation available at http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)
