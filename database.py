import sqlite3
from datetime import datetime
import json
from typing import List, Dict, Optional
import threading

class Database:
    def __init__(self, db_name='prompt_game.db'):
        self.db_name = db_name
        self.local = threading.local()
        self.init_db()
    
    def get_connection(self):
        """Get thread-local database connection for concurrent access"""
        if not hasattr(self.local, 'conn'):
            self.local.conn = sqlite3.connect(self.db_name, check_same_thread=False)
            self.local.conn.row_factory = sqlite3.Row
        return self.local.conn
    
    def init_db(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Rounds table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rounds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                round_number INTEGER UNIQUE NOT NULL,
                round_type TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Participants table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS participants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                status TEXT DEFAULT 'active',
                eligible_round INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Add eligible_round column if it doesn't exist (for existing databases)
        try:
            cursor.execute('ALTER TABLE participants ADD COLUMN eligible_round INTEGER DEFAULT 1')
            conn.commit()
        except:
            pass  # Column already exists
        
        # Migrate api_key to name column for existing databases
        try:
            cursor.execute('ALTER TABLE participants RENAME COLUMN api_key TO name')
            conn.commit()
        except:
            pass  # Already migrated or new database
        
        # Submissions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                participant_id INTEGER NOT NULL,
                round_id INTEGER NOT NULL,
                prompt TEXT NOT NULL,
                output TEXT,
                drive_url TEXT,
                score REAL DEFAULT 0,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (participant_id) REFERENCES participants (id),
                FOREIGN KEY (round_id) REFERENCES rounds (id),
                UNIQUE(participant_id, round_id)
            )
        ''')
        
        # Add drive_url column if it doesn't exist (for existing databases)
        try:
            cursor.execute('ALTER TABLE submissions ADD COLUMN drive_url TEXT')
            conn.commit()
        except:
            pass  # Column already exists
        
        # Create index for faster queries
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_submissions_round ON submissions(round_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_submissions_participant ON submissions(participant_id)')
        
        conn.commit()
        
        # Initialize rounds if not exists
        self._init_rounds()
    
    def _init_rounds(self):
        """Initialize the 3 game rounds"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        rounds = [
            (1, 'image', 'active'),
            (2, 'web_design', 'pending'),
            (3, 'video', 'pending')
        ]
        
        for round_num, round_type, status in rounds:
            cursor.execute('''
                INSERT OR IGNORE INTO rounds (round_number, round_type, status)
                VALUES (?, ?, ?)
            ''', (round_num, round_type, status))
        
        conn.commit()
    
    def register_participant(self, email: str, name: str) -> int:
        """Register or get participant ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check if participant exists
        cursor.execute('SELECT id, status FROM participants WHERE email = ?', (email,))
        result = cursor.fetchone()
        
        if result:
            participant_id = result['id']
            # Update name if changed
            cursor.execute('UPDATE participants SET name = ? WHERE id = ?', (name, participant_id))
            conn.commit()
            return participant_id
        else:
            cursor.execute('''
                INSERT INTO participants (email, name, status)
                VALUES (?, ?, 'active')
            ''', (email, name))
            conn.commit()
            return cursor.lastrowid
    
    def submit_prompt(self, participant_id: int, round_id: int, prompt: str, drive_url: str, output: str = '', status: str = 'completed'):
        """Submit a prompt with Google Drive URL"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO submissions 
            (participant_id, round_id, prompt, drive_url, output, status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (participant_id, round_id, prompt, drive_url, output, status))
        
        conn.commit()
        return cursor.lastrowid
    
    def get_active_round(self) -> Optional[Dict]:
        """Get currently active round"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM rounds WHERE status = "active" ORDER BY round_number LIMIT 1')
        result = cursor.fetchone()
        
        return dict(result) if result else None
    
    def get_round_by_number(self, round_number: int) -> Optional[Dict]:
        """Get round by number"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM rounds WHERE round_number = ?', (round_number,))
        result = cursor.fetchone()
        
        return dict(result) if result else None
    
    def get_round_by_id(self, round_id: int) -> Optional[Dict]:
        """Get round by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM rounds WHERE id = ?', (round_id,))
        result = cursor.fetchone()
        
        return dict(result) if result else None
    
    def update_round_status(self, round_number: int, status: str):
        """Update round status"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('UPDATE rounds SET status = ? WHERE round_number = ?', (status, round_number))
        conn.commit()
    
    def update_submission_score(self, submission_id: int, score: float):
        """Update submission score"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('UPDATE submissions SET score = ? WHERE id = ?', (score, submission_id))
        conn.commit()
    
    def get_leaderboard(self, round_id: Optional[int] = None) -> List[Dict]:
        """Get leaderboard with rankings"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if round_id:
            # Leaderboard for specific round
            cursor.execute('''
                SELECT 
                    p.email,
                    p.status as participant_status,
                    s.prompt,
                    s.output,
                    s.score,
                    s.round_id,
                    r.round_type,
                    r.round_number
                FROM submissions s
                JOIN participants p ON s.participant_id = p.id
                JOIN rounds r ON s.round_id = r.id
                WHERE s.round_id = ?
                ORDER BY s.score DESC, s.created_at ASC
            ''', (round_id,))
        else:
            # Overall leaderboard (sum of all scores)
            cursor.execute('''
                SELECT 
                    p.email,
                    p.status as participant_status,
                    SUM(s.score) as total_score,
                    COUNT(s.id) as rounds_completed
                FROM participants p
                LEFT JOIN submissions s ON p.id = s.participant_id
                GROUP BY p.id
                ORDER BY total_score DESC, rounds_completed DESC
            ''')
        
        results = cursor.fetchall()
        return [dict(row) for row in results]
    
    def get_all_submissions(self, round_id: Optional[int] = None) -> List[Dict]:
        """Get all submissions for judging"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if round_id:
            cursor.execute('''
                SELECT 
                    s.id,
                    s.participant_id,
                    p.email,
                    p.status as participant_status,
                    p.eligible_round,
                    s.round_id,
                    r.round_number,
                    r.round_type,
                    s.prompt,
                    s.output,
                    s.score,
                    s.status,
                    s.created_at
                FROM submissions s
                JOIN participants p ON s.participant_id = p.id
                JOIN rounds r ON s.round_id = r.id
                WHERE s.round_id = ?
                ORDER BY s.created_at DESC
            ''', (round_id,))
        else:
            # If no round_id specified, get active round submissions by default
            cursor.execute('''
                SELECT 
                    s.id,
                    s.participant_id,
                    p.email,
                    p.status as participant_status,
                    p.eligible_round,
                    s.round_id,
                    r.round_number,
                    r.round_type,
                    s.prompt,
                    s.output,
                    s.score,
                    s.status,
                    s.created_at
                FROM submissions s
                JOIN participants p ON s.participant_id = p.id
                JOIN rounds r ON s.round_id = r.id
                WHERE r.status = 'active'
                ORDER BY s.created_at DESC
            ''')
        
        results = cursor.fetchall()
        return [dict(row) for row in results]
    
    def eliminate_participant(self, participant_id: int):
        """Eliminate a participant"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('UPDATE participants SET status = "eliminated" WHERE id = ?', (participant_id,))
        conn.commit()
    
    def promote_participant(self, participant_id: int):
        """Promote a participant to next round (restore to active and increment eligible round)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Get current active round number
        cursor.execute('SELECT round_number FROM rounds WHERE status = "active" LIMIT 1')
        active_round_row = cursor.fetchone()
        
        if active_round_row:
            next_round = active_round_row['round_number'] + 1
            if next_round <= 3:
                # Set status to active and update eligible_round to next round
                cursor.execute(
                    'UPDATE participants SET status = "active", eligible_round = ? WHERE id = ?',
                    (next_round, participant_id)
                )
            else:
                # Already at final round, just restore active status
                cursor.execute(
                    'UPDATE participants SET status = "active" WHERE id = ?',
                    (participant_id,)
                )
        else:
            # No active round, just restore active status
            cursor.execute(
                'UPDATE participants SET status = "active" WHERE id = ?',
                (participant_id,)
            )
        
        conn.commit()
    
    def eliminate_bottom_participants(self, round_id: int, percentage: float = 0.3):
        """Eliminate bottom X% of participants after a round"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Get all participants with their scores for this round
        cursor.execute('''
            SELECT 
                p.id,
                COALESCE(s.score, 0) as score
            FROM participants p
            LEFT JOIN submissions s ON p.id = s.participant_id AND s.round_id = ?
            WHERE p.status = 'active'
            ORDER BY score ASC
        ''', (round_id,))
        
        participants = cursor.fetchall()
        total_active = len(participants)
        
        if total_active == 0:
            return 0
        
        # Calculate how many to eliminate
        eliminate_count = max(1, int(total_active * percentage))
        
        # Eliminate the bottom performers
        for i in range(eliminate_count):
            if i < len(participants):
                self.eliminate_participant(participants[i]['id'])
        
        return eliminate_count
    
    def get_participant_by_email(self, email: str) -> Optional[Dict]:
        """Get participant by email"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM participants WHERE email = ?', (email,))
        result = cursor.fetchone()
        
        return dict(result) if result else None
    
    def check_already_submitted(self, email: str, round_id: int) -> bool:
        """Check if participant already submitted for this round"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) as count 
            FROM submissions s
            JOIN participants p ON s.participant_id = p.id
            WHERE p.email = ? AND s.round_id = ?
        ''', (email, round_id))
        
        result = cursor.fetchone()
        return result['count'] > 0
    
    def delete_submission(self, submission_id: int):
        """Delete a submission"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM submissions WHERE id = ?', (submission_id,))
        conn.commit()
