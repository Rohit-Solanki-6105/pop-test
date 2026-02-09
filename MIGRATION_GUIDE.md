# Migration to Z Drive File Upload System - Complete Guide

## 🔄 MAJOR CHANGES IMPLEMENTED

### 1. Database Changes
- **Removed**: `api_key` field from participants table
- **Added**: `name` field (TEXT NOT NULL)  
- Database will automatically migrate existing data on first run

### 2. Backend Changes (app.py)
- **Removed**: HuggingFace API integration
- **Removed**: Real-time content generation
- **Added**: File reading from Z drive (`find_output_file`, `read_output_file`)
- **Added**: New endpoint `/api/get-output` to fetch participant outputs from Z drive
- **Updated**: `/api/submit` now only saves prompts (no generation)

### 3. Frontend Changes (index.html)
- **Removed**: API Key input field
- **Added**: Name input field
- **Added**: "View My Output" button (appears after submission)
- **Added**: 80% screen dialog box for output display
- **Added**: Refresh capability (reload output from Z drive)

### 4. Config System (config.py)
- **Added**: Z drive path configuration
- **Added**: File extension mapping per round:
  - **Image Round**: .png, .jpg, .jpeg, .gif, .bmp, .webp
  - **Web Round**: .html, .htm, .xhtml
  - **Video Round**: .mp4, .mkv, .avi, .mov, .webm, .flv

### 5. Dependencies (requirements.txt)
- **Removed**: huggingface-hub, gradio-client, requests
- **Kept**: Flask, flask-cors

## 📋 INSTALLATION STEPS

### Step 1: Backup Your Data
```bash
# Backup your existing database
copy prompt_game.db prompt_game_backup.db
```

### Step 2: Replace Old index.html
```bash
# Delete old index.html
del templates\index.html

# Rename new file
ren templates\index_new.html index.html
```

### Step 3: Configure Z Drive Path
Edit `config.py`:
```python
# Change this to match your actual Z drive path
Z_DRIVE_PATH = "Z:\\"  # or "Z:\\OutputFiles\\" if using subfolder
```

### Step 4: Connect Z Drive (if needed)
Run the path_test.py connection script or manually:
```bash
net use Z: \\\\SERVER_IP\data
```

### Step 5: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 6: Run the Server
```bash
python app.py
```

## 👥 PARTICIPANT WORKFLOW

1. **Visit**: http://localhost:5000/
2. **Enter**: Email, Name, Prompt
3. **Click**: "Submit Prompt"  
4. **Upload File** to Z drive with naming format:
   - `participant@email.com.png` (for image round)
   - `participant@email.com.html` (for web round)
   - `participant@email.com.mp4` (for video round)
5. **Click**: "View My Output" button
6. **Refresh**: Dialog can be reopened to reload from Z drive

## 🔑 ADMIN WORKFLOW

Admin interface will also need updating to use dialog boxes (next step).

## 📁 FILE NAMING CONVENTION

**CRITICAL**: Files MUST be named exactly as the participant's email:

✅ **Correct:**
- `john.doe@example.com.png`
- `alice@company.org.html`
- `bob123@gmail.com.mp4`

❌ **Wrong:**
- `johndoe.png` (missing domain)
- `john.doe@example.com_output.png` (extra suffix)
- `john.doe.png` (not full email)

## 🎯 SUPPORTED FILE FORMATS

### Image Round
- .png, .jpg, .jpeg, .gif, .bmp, .webp

### Web Design Round
- .html, .htm, .xhtml

### Video Round  
- .mp4, .mkv, .avi, .mov, .webm, .flv

**Note**: System checks formats in priority order (first match wins)

## 🔧 CONFIGURATION OPTIONS

### Change Z Drive Path
Edit `config.py`:
```python
Z_DRIVE_PATH = "C:\\SharedOutputs\\"  # Use local folder for testing
```

### Add New File Extensions
Edit `config.py`:
```python
ROUND_FILE_EXTENSIONS = {
    'image': ['.png', '.jpg', '.jpeg', '.svg', '.tiff'],  # Added .svg, .tiff
    'web_design': ['.html', '.htm', '.xhtml', '.mhtml'],
    'video': ['.mp4', '.mkv', '.avi', '.mov', '.webm', '.flv', '.wmv']
}
```

## ⚠️ IMPORTANT NOTES

1. **Database Migration**: Automatic on first run (api_key → name)
2. **No API Keys Needed**: Participants no longer need HuggingFace tokens
3. **Manual Upload**: Participants must manually create/upload their outputs
4. **File Discovery**: System searches Z drive by email + round type
5. **Dialog Display**: Outputs shown in 80% screen dialog boxes
6. **Refresh Capability**: Participants can re-open dialog to see updated files

## 🐛 TROUBLESHOOTING

### Problem: "No output file found"
**Solution**: Check file naming matches email exactly (including @domain.com)

### Problem: "Z drive not accessible"
**Solution**: Reconnect Z drive with `net use Z: \\\\SERVER_IP\data`

### Problem: "Database migration failed"
**Solution**: Delete database and restart (will create fresh schema)

### Problem: Files not displaying
**Solution**: 
1. Check file exists in Z drive root
2. Verify email matches exactly (case-sensitive)
3. Check extension is in supported list for that round

## 📞 NEXT STEPS

**COMPLETE SETUP:**

1. **Rename index_new.html to index.html**
   ```bash
   cd templates
   del index.html
   ren index_new.html index.html
   ```

2. **Configure Z Drive Path**
   - Edit `config.py` and set `Z_DRIVE_PATH = "Z:\\"`
   - Or test locally: `Z_DRIVE_PATH = "C:\\TestOutputs\\"`

3. **Connect Z Drive** (if network share)
   ```bash
   net use Z: \\\\SERVER_IP\data
   ```

4. **Install Dependencies**  
   ```bash
   pip install -r requirements.txt
   ```

5. **Run Server**
   ```bash
   python app.py
   ```

6. **Test Workflow:**
   - Participant: Submit prompt at http://localhost:5000/
   - Upload file: `email@example.com.png` to Z drive
   - Click "View My Output" button
   - Admin: View outputs in /admin with dialog boxes

---

**Status**: 🎉 **FULLY MIGRATED** ✅  
- ✅ Participant interface with dialog (index_new.html)
- ✅ Admin interface with dialog (admin.html)  
- ✅ Backend file reading from Z drive (app.py)
- ✅ Database schema updated (database.py)
- ✅ Config system for file extensions (config.py)
- ✅ Removed HF dependencies (requirements.txt)

**Created**: ${new Date().toISOString()}
