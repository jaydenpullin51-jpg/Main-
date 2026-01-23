# 📗 Google Sheets Export Setup Guide

This guide will help you set up Google Sheets integration so you can export prospects directly to Google Sheets with one click.

## 🎯 What You'll Get

After setup, you'll be able to:
- Export prospects directly to Google Sheets from the dashboard
- Automatically create formatted, shareable spreadsheets
- Get a public link to share with your team
- All prospects automatically sorted by priority score
- Beautiful formatting with color-coded headers

## 🚀 Setup Steps (10 minutes)

### Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **"Select a project"** dropdown at the top
3. Click **"New Project"**
4. Name it: `Podcast Prospect Finder`
5. Click **"Create"**
6. Wait for the project to be created (30 seconds)

### Step 2: Enable Google Sheets API

1. Make sure your new project is selected (check the top dropdown)
2. Go to [Google Sheets API](https://console.cloud.google.com/apis/library/sheets.googleapis.com)
3. Click **"Enable"**
4. Wait for it to enable (10 seconds)

### Step 3: Enable Google Drive API

1. Go to [Google Drive API](https://console.cloud.google.com/apis/library/drive.googleapis.com)
2. Click **"Enable"**
3. Wait for it to enable (10 seconds)

### Step 4: Create Service Account

1. Go to [Service Accounts](https://console.cloud.google.com/iam-admin/serviceaccounts)
2. Click **"Create Service Account"**
3. Enter details:
   - **Name**: `prospect-finder-bot`
   - **Description**: `Service account for podcast prospect finder`
4. Click **"Create and Continue"**
5. Skip the optional steps (click **"Continue"** then **"Done"**)

### Step 5: Create and Download Credentials

1. Find your new service account in the list
2. Click on the **email address** (it looks like `prospect-finder-bot@...`)
3. Go to the **"Keys"** tab
4. Click **"Add Key"** → **"Create new key"**
5. Select **"JSON"** format
6. Click **"Create"**
7. A JSON file will download automatically

### Step 6: Save Credentials to Project

1. Rename the downloaded file to: `google_credentials.json`
2. Move it to your project root directory (same folder as `find_prospects.py`)

Your project structure should now look like:
```
Main-/
├── google_credentials.json    ← New file here
├── find_prospects.py
├── prospect_finder/
├── dashboard/
└── ...
```

### Step 7: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install the Google Sheets libraries (`gspread`, `google-auth`, etc.)

### Step 8: Test It!

1. Start the dashboard:
   ```bash
   python dashboard/app.py
   ```

2. Open http://localhost:5000

3. The **"Export to Google Sheets"** button should now be enabled (green)

4. Click it to export your prospects!

## ✅ You're Done!

The tool will now:
- Create a new Google Sheet with your prospects
- Format it beautifully with colors and frozen headers
- Make it publicly viewable (but not editable)
- Give you a shareable link
- Open it automatically in your browser

## 🎨 What the Export Looks Like

Your Google Sheet will include:
- **Priority Score** (sorted highest to lowest)
- Username, Full Name, Platform
- Follower count, Posts/Week, Engagement Rate
- Category, Verified status
- **Priority Accounts Followed** (Andrew Tate, Sneako, etc.)
- Profile URL (clickable)
- Contact info (email, website)
- Bio
- Status tracking

All with:
- Color-coded header (purple)
- Frozen top row
- Optimal column widths
- Public share link

## 📤 How to Use

### From the Dashboard:

1. Apply filters (platform, category, min score)
2. Click **"Export to Google Sheets"**
3. Wait 5-10 seconds
4. Spreadsheet opens automatically
5. Share the URL with your team!

### From Command Line:

```bash
# Export all prospects
python prospect_finder/export/google_sheets_exporter.py

# Export only Instagram prospects with 100+ score
python prospect_finder/export/google_sheets_exporter.py --platform instagram --min-score 100

# Export with custom name
python prospect_finder/export/google_sheets_exporter.py --name "High Priority Prospects"

# Share with someone
python prospect_finder/export/google_sheets_exporter.py --name "My Prospects" --share your-team@email.com
```

## 🔒 Security Notes

### Is it safe?

Yes! The service account:
- Only has access to spreadsheets it creates
- Cannot access your personal Google Drive
- Cannot access other people's files
- Only creates and edits its own sheets

### Keep your credentials safe:

1. **Never commit** `google_credentials.json` to git (it's already in `.gitignore`)
2. **Don't share** the credentials file
3. If leaked, delete the service account and create a new one

### Public links:

Exported spreadsheets are **view-only** public by default. Anyone with the link can view but not edit.

To make private:
```python
# In google_sheets_exporter.py, comment out this line:
# spreadsheet.share('', perm_type='anyone', role='reader')
```

## 🛠️ Troubleshooting

### "Button is disabled"

**Problem**: Google Sheets button is grayed out

**Solution**:
1. Make sure `google_credentials.json` exists in project root
2. Check file name is exactly `google_credentials.json`
3. Restart the dashboard: `python dashboard/app.py`

### "Authentication failed"

**Problem**: Error when clicking export button

**Solution**:
1. Make sure you enabled **both** APIs:
   - Google Sheets API
   - Google Drive API
2. Download credentials again (Steps 5-6)
3. Make sure the JSON file is valid (open it in a text editor)

### "Permission denied"

**Problem**: Can't create spreadsheet

**Solution**:
1. Check that Google Sheets API is enabled
2. Make sure the service account has been created
3. Try creating a new service account and credentials

### "Module not found: gspread"

**Problem**: Import error

**Solution**:
```bash
pip install -r requirements.txt
```

### "No prospects found"

**Problem**: Successful export but empty sheet

**Solution**:
1. Run some searches first to populate database
2. Adjust your filters (lower min score)
3. Check that prospects exist: open http://localhost:5000

## 💡 Pro Tips

### 1. Create separate exports for different campaigns

```bash
python prospect_finder/export/google_sheets_exporter.py --name "Instagram Coaches - January 2024"
python prospect_finder/export/google_sheets_exporter.py --name "High Priority - Follow Tate"
```

### 2. Share with your team

```bash
python prospect_finder/export/google_sheets_exporter.py --share teammate@email.com
```

They'll get edit access to the sheet.

### 3. Filter before exporting

Use the dashboard filters to narrow down prospects:
- Platform: Instagram only
- Category: Coaches only
- Min Score: 100+ (high priority)
- Status: New (not contacted yet)

Then export to get a targeted list.

### 4. Schedule automatic exports

Create a script that exports daily:

```python
# daily_export.py
from prospect_finder.export.google_sheets_exporter import GoogleSheetsExporter
from datetime import datetime

exporter = GoogleSheetsExporter()
name = f"Daily Prospects - {datetime.now().strftime('%Y-%m-%d')}"
exporter.export_prospects(spreadsheet_name=name, min_score=80)
```

Run with cron:
```bash
0 9 * * * cd /path/to/project && python daily_export.py
```

### 5. Import to your CRM

Google Sheets can be imported to most CRMs:
- **HubSpot**: File → Import → Google Sheets
- **Salesforce**: Data Import Wizard
- **Airtable**: Import CSV (download from Sheets first)

## 🆘 Need Help?

If you're stuck:

1. **Check the credentials file**: Open `google_credentials.json` and make sure it looks like:
   ```json
   {
     "type": "service_account",
     "project_id": "...",
     "private_key_id": "...",
     ...
   }
   ```

2. **Verify APIs are enabled**:
   - [Check Google Sheets API](https://console.cloud.google.com/apis/library/sheets.googleapis.com)
   - [Check Google Drive API](https://console.cloud.google.com/apis/library/drive.googleapis.com)

3. **Test authentication manually**:
   ```bash
   python prospect_finder/export/google_sheets_exporter.py --name "Test Export"
   ```

4. **Check dashboard logs**: Look for errors in the terminal where you ran `python dashboard/app.py`

---

**Ready to export?** Click the green **"Export to Google Sheets"** button in the dashboard! 📗
