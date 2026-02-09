# ✅ Pre-Event Checklist

## 📋 Before Event Day

### Setup (One Time)
- [ ] Install Python 3.8+
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Run admin setup: `python admin_setup.py`
- [ ] Test server startup: `python app.py`
- [ ] Verify all 3 URLs load correctly
- [ ] Test participant submission flow
- [ ] Test admin login
- [ ] Test scoring and elimination

### Configuration
- [ ] Set custom admin credentials (not default)
- [ ] Test Google AI API with sample keys
- [ ] Verify server is accessible on network (if needed)
- [ ] Prepare backup admin credentials
- [ ] Save admin credentials securely

### Communication
- [ ] Prepare participant instructions email/doc
- [ ] Include participant portal URL
- [ ] Include API key signup link
- [ ] Explain "one submission per round" rule
- [ ] Set competition timeline

## 🎯 Event Day - Before Start

### System Check
- [ ] Start server: `python app.py`
- [ ] Verify admin panel loads
- [ ] Login to admin panel
- [ ] Check all rounds show as "pending"
- [ ] Open leaderboard in separate tab/screen
- [ ] Have admin guide open for reference

### Participant Communication
- [ ] Share participant portal URL
- [ ] Remind to get Google AI API keys
- [ ] Clarify round timings
- [ ] Explain scoring system
- [ ] Answer pre-event questions

## 🏁 During Competition

### Round 1: Image Generation
- [ ] Activate Round 1 in admin panel
- [ ] Announce round start to participants
- [ ] Monitor submission count
- [ ] Allow time for all submissions
- [ ] Judge all submissions (score 0-100)
- [ ] Review scores for fairness
- [ ] Eliminate bottom 30%
- [ ] Complete Round 1 (auto-activates Round 2)

### Round 2: Web Design
- [ ] Confirm Round 2 is active
- [ ] Announce round start
- [ ] Monitor submissions
- [ ] Judge all submissions
- [ ] Eliminate bottom 30%
- [ ] Complete Round 2 (auto-activates Round 3)

### Round 3: Video Creation
- [ ] Confirm Round 3 is active
- [ ] Announce final round
- [ ] Monitor submissions
- [ ] Judge all submissions carefully
- [ ] Final elimination (optional)
- [ ] Complete Round 3

## 🏆 After Competition

### Winners
- [ ] Check final leaderboard
- [ ] Verify top 3 rankings
- [ ] Screenshot leaderboard
- [ ] Announce winners
- [ ] Distribute prizes (if any)

### Cleanup
- [ ] Pause all rounds
- [ ] Export data if needed
- [ ] Thank participants
- [ ] Collect feedback
- [ ] Save database backup

## 🆘 Emergency Contacts

Admin Credentials: _____________________

Technical Support: _____________________

Participant Questions: _____________________

## 📊 Quick Stats to Monitor

- Total Participants: _____
- Active Participants: _____
- Submissions Per Round: _____
- Average Scores: _____

## 🔧 Emergency Actions

### If server crashes:
```powershell
Ctrl+C
python app.py
```

### If need to pause competition:
- Click "Pause All Rounds" in admin panel

### If need to reset database:
```powershell
# WARNING: Deletes all data!
rm prompt_game.db
python app.py
```

### If admin locked out:
```powershell
python admin_setup.py
# Create new credentials
```

## 💡 Success Tips

✅ Judge consistently across all submissions
✅ Keep communication clear and timely
✅ Monitor leaderboard on big screen if possible
✅ Take breaks between rounds for judging
✅ Have fun and encourage creativity!

## 📝 Notes Section

Event Date: _____________________

Start Time: _____________________

Expected Participants: _____________________

Notes:
_____________________________________
_____________________________________
_____________________________________
_____________________________________

---

**Good luck with your Prompt Engineering Game! 🎉**
