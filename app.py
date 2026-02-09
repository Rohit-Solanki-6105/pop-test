from flask import Flask, render_template, request, jsonify, send_from_directory, session
from flask_cors import CORS
from concurrent.futures import ThreadPoolExecutor
import os
from datetime import datetime
import json
from database import Database
import threading
import hashlib
import secrets
import base64
from config import Z_DRIVE_PATH, ROUND_FILE_EXTENSIONS

app = Flask(__name__)

# Load or create stable secret key
SECRET_KEY_FILE = 'secret_key.txt'
if os.path.exists(SECRET_KEY_FILE):
    with open(SECRET_KEY_FILE, 'r') as f:
        app.secret_key = f.read().strip()
    print("✓ Loaded existing secret key")
else:
    app.secret_key = secrets.token_hex(32)
    with open(SECRET_KEY_FILE, 'w') as f:
        f.write(app.secret_key)
    print("✓ Generated new secret key")

CORS(app)

# Initialize database
db = Database()

# Thread pool for concurrent request handling
executor = ThreadPoolExecutor(max_workers=100)

# Load admin credentials from file or use defaults
try:
    with open('admin_credentials.json', 'r') as f:
        ADMIN_CREDENTIALS = json.load(f)
    print("✓ Loaded custom admin credentials")
except FileNotFoundError:
    # Default credentials (use admin_setup.py to change)
    ADMIN_CREDENTIALS = {
        'username': 'admin',
        'password_hash': hashlib.sha256('admin6105'.encode()).hexdigest()  # Default: admin6105
    }
    print("⚠ Using default admin credentials (username: admin, password: admin6105)")


def find_output_file(email: str, round_type: str):
    """Find output file for participant email from Z drive"""
    try:
        # Get possible extensions for this round type
        extensions = ROUND_FILE_EXTENSIONS.get(round_type, [])
        
        # Try each extension
        for ext in extensions:
            file_path = os.path.join(Z_DRIVE_PATH, f"{email}{ext}")
            if os.path.exists(file_path):
                print(f"✓ Found file: {file_path}")
                return file_path, ext
        
        return None, None
    except Exception as e:
        print(f"Error finding file: {e}")
        return None, None


def read_output_file(file_path: str, ext: str, round_type: str):
    """Read output file and return appropriate data format"""
    try:
        if round_type == 'image':
            # Read image as base64
            with open(file_path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode('utf-8')
            
            # Determine mime type
            mime_type = 'image/png'
            if ext in ['.jpg', '.jpeg']:
                mime_type = 'image/jpeg'
            elif ext == '.gif':
                mime_type = 'image/gif'
            elif ext == '.webp':
                mime_type = 'image/webp'
            
            return {
                "success": True,
                "output": f"data:{mime_type};base64,{image_data}",
                "type": "image"
            }
            
        elif round_type == 'web_design':
            # Read HTML file as text
            with open(file_path, 'r', encoding='utf-8') as f:
                html_code = f.read()
            
            return {
                "success": True,
                "output": html_code,
                "type": "code"
            }
            
        elif round_type == 'video':
            # Read video as base64
            with open(file_path, 'rb') as f:
                video_data = base64.b64encode(f.read()).decode('utf-8')
            
            # Determine mime type
            mime_type = 'video/mp4'
            if ext == '.mkv':
                mime_type = 'video/x-matroska'
            elif ext == '.webm':
                mime_type = 'video/webm'
            elif ext == '.avi':
                mime_type = 'video/x-msvideo'
            elif ext == '.mov':
                mime_type = 'video/quicktime'
            
            return {
                "success": True,
                "output": f"data:{mime_type};base64,{video_data}",
                "type": "video"
            }
    except Exception as e:
        print(f"Error reading file: {e}")
        return {
            "success": False,
            "error": f"Failed to read file: {str(e)}"
        }
    
# Routes
@app.route('/')
def index():
    """Main participant interface"""
    return render_template('index.html')

@app.route('/admin')
def admin():
    """Admin judging interface"""
    if not session.get('admin_logged_in'):
        return render_template('admin_login.html')
    return render_template('admin.html')

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    """Admin login"""
    try:
        data = request.json
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()
        
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        if username == ADMIN_CREDENTIALS['username'] and password_hash == ADMIN_CREDENTIALS['password_hash']:
            session['admin_logged_in'] = True
            session['admin_username'] = username
            return jsonify({"success": True, "message": "Login successful"})
        else:
            return jsonify({"success": False, "error": "Invalid credentials"}), 401
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/admin/logout', methods=['POST'])
def admin_logout():
    """Admin logout"""
    session.pop('admin_logged_in', None)
    session.pop('admin_username', None)
    return jsonify({"success": True, "message": "Logged out successfully"})

@app.route('/leaderboard')
def leaderboard_page():
    """Leaderboard page"""
    return render_template('leaderboard.html')

@app.route('/api/active-round', methods=['GET'])
def get_active_round():
    """Get currently active round"""
    try:
        round_data = db.get_active_round()
        if round_data:
            return jsonify({
                "success": True,
                "round": round_data
            })
        else:
            return jsonify({
                "success": False,
                "message": "No active round"
            })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/check-submission', methods=['POST'])
def check_submission():
    """Check if user has already submitted for active round"""
    try:
        data = request.json
        email = data.get('email', '').strip()
        
        if not email:
            return jsonify({"success": False, "error": "Email required"}), 400
        
        active_round = db.get_active_round()
        if not active_round:
            return jsonify({"success": False, "error": "No active round"}), 400
        
        has_submitted = db.check_already_submitted(email, active_round['id'])
        
        return jsonify({
            "success": True,
            "has_submitted": has_submitted,
            "round_id": active_round['id']
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500



@app.route('/api/submit', methods=['POST'])
def submit_prompt():
    """Handle prompt submission - saves prompt and looks for uploaded file"""
    try:
        data = request.json
        email = data.get('email', '').strip()
        name = data.get('name', '').strip()
        prompt = data.get('prompt', '').strip()
        
        if not email or not name or not prompt:
            return jsonify({"success": False, "error": "Missing required fields"}), 400
        
        # Get active round
        active_round = db.get_active_round()
        if not active_round:
            return jsonify({"success": False, "error": "No active round"}), 400
        
        round_id = active_round['id']
        round_type = active_round['round_type']
        round_number = active_round['round_number']
        
        # Check if already submitted
        if db.check_already_submitted(email, round_id):
            return jsonify({"success": False, "error": "You have already submitted for this round"}), 400
        
        # Register or get participant
        participant_id = db.register_participant(email, name)
        
        # Check if participant is eliminated or not eligible for this round
        participant = db.get_participant_by_email(email)
        if participant and participant['status'] == 'eliminated':
            return jsonify({"success": False, "error": "You have been eliminated from the competition"}), 403
        
        # Check if participant is eligible for this round
        if participant and participant.get('eligible_round', 1) < round_number:
            return jsonify({"success": False, "error": f"You are not yet eligible for Round {round_number}. Wait for admin to promote you."}), 403
        
        # Save prompt (output will be loaded from file when needed)
        db.submit_prompt(participant_id, round_id, prompt, "", 'completed')
        
        return jsonify({
            "success": True, 
            "message": f"Prompt saved! Now upload your output file as: {email}.extension to Z drive and refresh to see it."
        })
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/get-output', methods=['GET'])
def get_output():
    """Get output file for a participant's submission"""
    try:
        email = request.args.get('email', '').strip()
        round_id = request.args.get('round_id', type=int)
        
        if not email:
            return jsonify({"success": False, "error": "Email required"}), 400
        
        # Get round info
        if round_id:
            round_data = db.get_round_by_id(round_id)
        else:
            round_data = db.get_active_round()
        
        if not round_data:
            return jsonify({"success": False, "error": "Round not found"}), 404
        
        round_type = round_data['round_type']
        
        # Find the output file
        file_path, ext = find_output_file(email, round_type)
        
        if not file_path:
            return jsonify({
                "success": False, 
                "error": f"No output file found. Please upload {email}.extension to Z drive."
            }), 404
        
        # Read and return the file
        result = read_output_file(file_path, ext, round_type)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard():
    """Get leaderboard data"""
    try:
        round_id = request.args.get('round_id', type=int)
        leaderboard_data = db.get_leaderboard(round_id)
        
        return jsonify({
            "success": True,
            "leaderboard": leaderboard_data
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/admin/submissions', methods=['GET'])
def get_submissions():
    """Get all submissions for judging"""
    if not session.get('admin_logged_in'):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    try:
        round_id = request.args.get('round_id', type=int)
        submissions = db.get_all_submissions(round_id)
        
        return jsonify({
            "success": True,
            "submissions": submissions
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/admin/score', methods=['POST'])
def update_score():
    """Update submission score"""
    if not session.get('admin_logged_in'):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    try:
        data = request.json
        submission_id = data.get('submission_id')
        score = data.get('score')
        
        if submission_id is None or score is None:
            return jsonify({"success": False, "error": "Missing required fields"}), 400
        
        db.update_submission_score(submission_id, score)
        
        return jsonify({"success": True, "message": "Score updated"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/admin/round/activate', methods=['POST'])
def activate_round():
    """Activate a specific round"""
    if not session.get('admin_logged_in'):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    try:
        data = request.json
        round_number = data.get('round_number')
        
        if round_number is None:
            return jsonify({"success": False, "error": "Missing round_number"}), 400
        
        # Deactivate all rounds first
        for i in [1, 2, 3]:
            db.update_round_status(i, 'completed' if i < round_number else 'pending')
        
        # Activate the specified round
        db.update_round_status(round_number, 'active')
        
        return jsonify({"success": True, "message": f"Round {round_number} activated"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/admin/eliminate', methods=['POST'])
def eliminate_participants():
    """Eliminate bottom performers after a round"""
    if not session.get('admin_logged_in'):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    try:
        data = request.json
        round_id = data.get('round_id')
        percentage = data.get('percentage', 0.3)
        
        if round_id is None:
            return jsonify({"success": False, "error": "Missing round_id"}), 400
        
        eliminated_count = db.eliminate_bottom_participants(round_id, percentage)
        
        return jsonify({
            "success": True,
            "message": f"Eliminated {eliminated_count} participants"
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/admin/eliminate-participant', methods=['POST'])
def eliminate_single_participant():
    """Eliminate a specific participant"""
    if not session.get('admin_logged_in'):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    try:
        data = request.json
        participant_id = data.get('participant_id')
        
        if participant_id is None:
            return jsonify({"success": False, "error": "Missing participant_id"}), 400
        
        db.eliminate_participant(participant_id)
        
        return jsonify({
            "success": True,
            "message": "Participant eliminated"
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/admin/promote-participant', methods=['POST'])
def promote_single_participant():
    """Promote a participant to next round (restore active status)"""
    if not session.get('admin_logged_in'):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    try:
        data = request.json
        participant_id = data.get('participant_id')
        
        if participant_id is None:
            return jsonify({"success": False, "error": "Missing participant_id"}), 400
        
        db.promote_participant(participant_id)
        
        return jsonify({
            "success": True,
            "message": "Participant promoted to next round"
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/admin/delete-submission', methods=['POST'])
def delete_submission():
    """Delete a specific submission"""
    if not session.get('admin_logged_in'):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    try:
        data = request.json
        submission_id = data.get('submission_id')
        
        if submission_id is None:
            return jsonify({"success": False, "error": "Missing submission_id"}), 400
        
        db.delete_submission(submission_id)
        
        return jsonify({
            "success": True,
            "message": "Submission deleted"
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/admin/round/complete', methods=['POST'])
def complete_round():
    """Complete the active round and move to next"""
    if not session.get('admin_logged_in'):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    try:
        active_round = db.get_active_round()
        if not active_round:
            return jsonify({"success": False, "error": "No active round"}), 400
        
        current_round = active_round['round_number']
        
        # Mark current round as completed
        db.update_round_status(current_round, 'completed')
        
        # Activate next round if exists
        if current_round < 3:
            db.update_round_status(current_round + 1, 'active')
            return jsonify({
                "success": True,
                "message": f"Round {current_round} completed. Round {current_round + 1} activated."
            })
        else:
            return jsonify({
                "success": True,
                "message": "All rounds completed! Check leaderboard for final results."
            })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/admin/round/pause', methods=['POST'])
def pause_round():
    """Pause all rounds (no active round)"""
    if not session.get('admin_logged_in'):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    try:
        active_round = db.get_active_round()
        if active_round:
            db.update_round_status(active_round['round_number'], 'pending')
        return jsonify({"success": True, "message": "All rounds paused"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/rounds', methods=['GET'])
def get_all_rounds():
    """Get all rounds"""
    try:
        rounds = []
        for i in [1, 2, 3]:
            round_data = db.get_round_by_number(i)
            if round_data:
                rounds.append(round_data)
        
        return jsonify({"success": True, "rounds": rounds})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 Prompt Engineering Game Server Starting...")
    print("=" * 60)
    print()
    print("📍 Participant Interface: http://localhost:5000/")
    print("👨‍💼 Admin Panel: http://localhost:5000/admin")
    print("🏆 Leaderboard: http://localhost:5000/leaderboard")
    print()
    print(f"👤 Admin Username: {ADMIN_CREDENTIALS['username']}")
    print("🔑 Run 'python admin_setup.py' to change credentials")
    print()
    print("⚡ Ready to handle 100+ concurrent participants!")
    print("=" * 60)
    app.run(debug=True, threaded=True, host='0.0.0.0', port=5000)
