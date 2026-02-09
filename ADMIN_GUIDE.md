# 🎯 Quick Reference - Admin Commands

## Starting the Server
```bash
python app.py
```

## Admin Setup (First Time)
```bash
python admin_setup.py
```

## Default Credentials
- **Username**: admin
- **Password**: admin123

## URLs
- Participant: http://localhost:5000/
- Admin: http://localhost:5000/admin
- Leaderboard: http://localhost:5000/leaderboard

## Admin Panel Controls

### Round Management
1. **Activate Round** - Start a specific round (1, 2, or 3)
2. **Complete Round** - Finish current round and auto-activate next
3. **Pause All Rounds** - Stop all rounds (emergency brake)

### Judging
1. **View Submissions** - See all participant submissions
2. **Assign Scores** - Rate each submission 0-100
3. **Eliminate Bottom 30%** - Remove low performers

### Statistics
- Total Submissions
- Active Participants  
- Average Score
- Rounds Completed

## Competition Flow

```
1. Admin Login
2. Activate Round 1 (Image)
3. Participants Submit
4. Judge & Score
5. Eliminate Bottom 30%
6. Complete Round 1
7. Round 2 Auto-Activates
8. Repeat steps 3-6 for Round 2
9. Complete Round 2
10. Round 3 Auto-Activates
11. Final Judging
12. Check Leaderboard for Winners
13. Pause All Rounds
```

## Troubleshooting

### Can't Login to Admin
- Check credentials: default is admin/admin123
- Run `python admin_setup.py` to reset

### No Active Round
- Admin must activate a round manually
- Click on Round 1, 2, or 3 to activate

### Participants Can't Submit
- Check if round is active
- Verify they haven't already submitted
- Check if they're eliminated

### Need to Reset Everything
- Delete `prompt_game.db` file
- Restart the server
- Database will recreate automatically

## Tips

✅ Always judge all submissions before eliminating
✅ Use "Complete Round" to auto-advance
✅ Monitor leaderboard in real-time
✅ Keep admin credentials secure
✅ Export data before resetting database

## Emergency Commands

**Stop Server**: Ctrl+C in terminal
**Reset Database**: Delete prompt_game.db
**Reset Admin**: Run admin_setup.py
**Check Logs**: Look at terminal output
