# 🎯 Prompt Engineering Game Platform

A professional, production-ready platform for hosting prompt engineering competitions with up to 100+ concurrent participants. Built for Google AI API integration with 3 exciting rounds: Image Generation, Web Design, and Video Creation.

## 🌟 Features

### For Participants
- **3 Competitive Rounds**: Image, Web Design, and Video
- **Real-time Submissions**: Concurrent submission handling for 100+ users
- **One Shot Per Round**: Strategic single submission per round
- **Live Leaderboard**: Real-time rankings and elimination status

### For Organizers/Judges
- **Secure Admin Panel**: Password-protected control panel
- **Admin Setup Script**: Easy credential management via `admin_setup.py`
- **Round Management**: Activate, complete, or pause rounds
- **Scoring System**: 0-100 point scale for each submission
- **Elimination Feature**: Automatically eliminate bottom 30% after each round
- **Statistics Dashboard**: Live stats on participants and submissions

### Technical Highlights
- **Concurrent Processing**: ThreadPoolExecutor with 100 worker threads
- **Thread-Safe Database**: SQLite with connection pooling
- **Google Gemini API**: Integrated for all three content types
- **Responsive Design**: Works perfectly on desktop and mobile
- **Auto-refresh**: Leaderboard updates every 15 seconds

## 📋 Prerequisites

- Python 3.8 or higher
- Google AI API key (Get from: https://makersuite.google.com/app/apikey)
- Windows/Linux/macOS

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. (Optional) Set Up Admin Credentials

```bash
python admin_setup.py
```

Default credentials are: **username**: `admin`, **password**: `admin123`

### 3. Run the Server

```bash
python app.py
```

The server will start on `http://localhost:5000`

### 4. Access the Platform

- **Participant Portal**: http://localhost:5000/
- **Leaderboard**: http://localhost:5000/leaderboard
- **Admin Panel**: http://localhost:5000/admin (requires login)

## 📁 Project Structure

```
power-of-prompt/
├── app.py                 # Main Flask application with API endpoints
├── database.py            # Database models and operations
├── admin_setup.py         # Script to configure admin credentials
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── prompt_game.db        # SQLite database (auto-created)
├── admin_credentials.json # Admin credentials (created by admin_setup.py)
└── templates/
    ├── index.html        # Participant interface
    ├── admin_login.html  # Admin login page
    ├── admin.html        # Admin/judge panel
    └── leaderboard.html  # Live leaderboard
```

## 🎮 How to Run the Competition

### Step 0: Setup Admin (First Time Only)
```bash
python admin_setup.py
```
Choose option 1 to create admin credentials, or use defaults (admin/admin123).

### Step 1: Start the Server
```bash
python app.py
```

### Step 2: Admin Setup
1. Open the Admin Panel: http://localhost:5000/admin
2. Login with your credentials
3. Activate Round 1 (Image Generation)
4. Share the participant portal link with contestants

### Step 3: Participants Submit
1. Participants visit: http://localhost:5000/
2. Enter email and Google AI API key
3. Write their creative prompt
4. Submit (one submission per round only!)

### Step 4: Judge Submissions
1. In Admin Panel, view all submissions
2. Review prompts and generated outputs
3. Assign scores (0-100) to each submission
4. Click "Eliminate Bottom 30%" when ready

### Step 5: Complete Round & Continue
1. Click "Complete Current Round" button
2. System automatically activates the next round
3. Repeat judging process for Round 2 (Web Design)
4. Complete Round 2, then activate Round 3 (Video)
5. Final judging and elimination

### Step 6: View Winners
- Check the leaderboard for final rankings
- Top 3 get medals: 🥇 🥈 🥉
- Use "Pause All Rounds" when competition is over

## 🔧 Configuration

### Database
The system uses SQLite by default, stored in `prompt_game.db`. The database is automatically created on first run with:
- **rounds** table: Manages 3 game rounds
- **participants** table: Stores participant info
- **submissions** table: Stores prompts and outputs

### API Integration
Participants use their own Google AI API keys. The system supports:
- **Image Round**: Gemini 1.5 Flash for image descriptions
- **Web Design Round**: Gemini 1.5 Pro for HTML/CSS/JS generation
- **Video Round**: Gemini 1.5 Pro for video storyboards

### Concurrent Handling
- ThreadPoolExecutor with 100 workers
- Thread-safe database connections
- Timeout protection (60 seconds per request)

## 📊 Data Storage

As per requirements, only the following data is stored:

| Field | Type | Description |
|-------|------|-------------|
| Email | TEXT | Participant email |
| Prompt | TEXT | Submitted prompt |
| Output | TEXT | Generated content (Image URL / Code / Video URL) |

Additional fields for competition management:
- Score (0-100)
- Round number
- Participant status (active/eliminated)
- Timestamp

## 🎨 Round Types

### Round 1: Image Generation 🖼️
- Participants write prompts for image generation
- Gemini generates image descriptions/concepts
- Judged on creativity and detail

### Round 2: Web Design 🌐
- Participants write prompts for web pages
- Gemini generates complete HTML/CSS/JS code
- Judged on design quality and functionality

### Round 3: Video Creation 🎥
- Participants write prompts for video content
- Gemini generates video storyboards/descriptions
- Judged on creativity and production value

## 🔒 Security & Admin Management

### Admin Credentials
- **Default**: username=`admin`, password=`admin123`
- **Change**: Run `python admin_setup.py` to set custom credentials
- **Stored**: Credentials saved in `admin_credentials.json` (gitignore this file!)
- **Protected**: All admin endpoints require authentication

### Security Features
- Session-based authentication for admin panel
- Password hashing with SHA-256
- API keys stored per participant (not shared)
- Input validation on all forms
- SQL injection protection via parameterized queries
- CORS enabled for API access

### Admin Panel Features
- **Activate Round**: Start a specific round
- **Complete Round**: Finish current round and auto-activate next
- **Pause All**: Stop all rounds (no active round)
- **Judge Submissions**: Score each submission 0-100
- **Eliminate**: Remove bottom 30% performers
- **View Stats**: Real-time statistics dashboard
- **Logout**: Secure session termination

## 🚀 Scaling for Large Events

The platform is designed to handle 100+ concurrent participants:

1. **Thread Pool**: 100 concurrent workers
2. **Database**: Connection pooling with thread-local storage
3. **Timeout Protection**: 60s per request prevents hanging
4. **Async Processing**: Non-blocking submission handling

For events larger than 100 participants, consider:
- Increasing `max_workers` in app.py
- Using PostgreSQL instead of SQLite
- Deploying with Gunicorn + Nginx
- Adding Redis for caching

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Change port in app.py:
app.run(debug=True, threaded=True, host='0.0.0.0', port=5001)
```

### Database Locked Error
- SQLite has limits with concurrent writes
- For production, migrate to PostgreSQL

### API Rate Limits
- Each participant uses their own API key
- Distribute load across multiple keys
- Add rate limiting if needed

## 📝 Sample Prompts

Participants create their own prompts without templates. Here are examples for inspiration:

### Image Generation
```
A futuristic neon Tokyo street at night with hovering vehicles,
holographic advertisements, and rain-soaked pavement reflecting
colorful lights in cyberpunk style
```

### Web Design
```
Create a modern, minimalist landing page for an AI startup
with gradient background, animated hero section, feature cards
with icons, testimonials, and a call-to-action button
```

### Video Creation
```
A 10-second animation showing the transformation of a caterpillar
into a butterfly, with smooth transitions, particle effects,
and uplifting background music
```

## 🏆 Winner Determination

Winners are determined by:
1. **Total Score**: Sum of scores across all rounds
2. **Tiebreaker**: Number of rounds completed
3. **Final Tiebreaker**: Submission timestamp (earlier wins)

## 📈 Future Enhancements

Potential additions:
- [ ] Export leaderboard to CSV/PDF
- [ ] Email notifications for eliminations
- [ ] Voting system for peer judging
- [ ] Multi-judge scoring with averaging
- [ ] Real-time chat for participants
- [ ] Integration with actual image/video generation APIs
- [ ] Team competition mode
- [ ] Practice rounds

## 📄 License

This project is provided as-is for educational and competition purposes.

## 👨‍💻 Support

For issues or questions during your event:
1. Check the browser console for errors
2. Review server logs in terminal
3. Verify API keys are valid
4. Ensure stable internet connection

## 🎉 Good Luck!

May the best prompt engineer win! 🚀

---

**Built with ❤️ using Flask, Google Gemini API, and modern web technologies**
