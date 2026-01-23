# 🎙️ Podcast Prospect Finder

A comprehensive tool to find and manage podcast guest prospects for **Tyson Hockley's Podcast**. This tool automatically discovers, scores, and prioritizes influencers, coaches, and brand owners on Instagram and Twitter/X.

## 🎯 What It Does

Finds prospects who match these criteria:
- **Under 30,000 followers** (micro to medium influencers)
- **Post 7+ times per week** (active accounts)
- **Categories**: Influencers, Information Product Coaches, Ecom/Brand Owners
- **PRIORITY BOOST**: Automatically prioritizes prospects who follow Andrew Tate, Sneako, Tristan Tate, or Nick Fuentes

## ✨ Features

### Intelligent Lead Scoring
- Automatically calculates priority scores (0-150)
- Bonus points for:
  - Following priority accounts (+30 per account)
  - High engagement rates (+20)
  - Consistent posting (+15)
  - Verified accounts (+10)
  - Business accounts (+10)

### Multi-Platform Search
- **Instagram**: Search by hashtag, location, or followers of specific accounts
- **Twitter/X**: Search by keywords or followers of specific accounts

### Professional Dashboard
- View all prospects in a beautiful web interface
- Filter by platform, category, score, and status
- Sort by priority score, followers, engagement, or posting frequency
- Track contact status and manage outreach
- **Export to Excel** for CRM/outreach tools
- **Export to Google Sheets** with one click (formatted & shareable)

### Smart Categorization
- Automatically categorizes prospects based on bio analysis
- Identifies coaches, influencers, and ecom/brand owners
- Calculates engagement rates and posting frequency

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up API Credentials

Copy the example environment file:
```bash
cp .env.example .env
```

Edit `.env` and add your credentials:

#### Instagram (Required)
- Create a dedicated Instagram account for scraping
- Add username and password to `.env`

#### Twitter/X (Optional but Recommended)
1. Go to https://developer.twitter.com/en/portal/dashboard
2. Create a new app
3. Generate API keys and tokens
4. Add to `.env` file

#### Google Sheets Export (Optional)
To enable one-click export to Google Sheets:
1. Follow the [Google Sheets Setup Guide](GOOGLE_SHEETS_SETUP.md)
2. Takes ~10 minutes
3. Creates formatted, shareable spreadsheets automatically

### 3. Run Your First Search

#### Instagram Search by Hashtag
```bash
python prospect_finder/scrapers/instagram_scraper.py --hashtag entrepreneur --max 50
```

#### Instagram Search by Location
```bash
python prospect_finder/scrapers/instagram_scraper.py --location "Los Angeles" --max 50
```

#### Instagram Search Followers
```bash
python prospect_finder/scrapers/instagram_scraper.py --followers andrewtaterealnews --max 100
```

#### Twitter Search by Keyword
```bash
python prospect_finder/scrapers/twitter_scraper.py --keyword "online business" --max 100
```

#### Twitter Search Followers
```bash
python prospect_finder/scrapers/twitter_scraper.py --followers Cobratate --max 100
```

### 4. View Results in Dashboard

```bash
python dashboard/app.py
```

Then open: http://localhost:5000

## 📊 How the Scoring System Works

### Base Score: 50 points

### Bonuses:
- **Priority Follows** (+30 per account): Follows Andrew Tate, Sneako, Tristan Tate, or Nick Fuentes
- **High Engagement** (+20): Engagement rate >= 5%
- **Consistent Posting** (+15): Posts 10+ times per week
- **Verified Account** (+10): Has verified badge
- **Business Account** (+10): Is a business profile

### Example Scores:
- **150 points** (MAX): Follows all 4 priority accounts, 10+ posts/week, 5%+ engagement, verified
- **100+ points**: High priority - immediate outreach
- **80-99 points**: Medium priority - good prospects
- **50-79 points**: Lower priority - consider based on other factors

## 🎯 Best Search Strategies

### 1. Follow the Money (Highest Priority)
Search followers of the priority accounts:
```bash
# Instagram
python prospect_finder/scrapers/instagram_scraper.py --followers andrewtaterealnews --max 200
python prospect_finder/scrapers/instagram_scraper.py --followers cobratate --max 200

# Twitter
python prospect_finder/scrapers/twitter_scraper.py --followers Cobratate --max 200
python prospect_finder/scrapers/twitter_scraper.py --followers sneako --max 200
```

### 2. Search by Niche Keywords

**For Coaches:**
```bash
python prospect_finder/scrapers/instagram_scraper.py --hashtag businesscoach --max 100
python prospect_finder/scrapers/twitter_scraper.py --keyword "business coach" --max 100
```

**For Ecom/Brands:**
```bash
python prospect_finder/scrapers/instagram_scraper.py --hashtag ecommerce --max 100
python prospect_finder/scrapers/instagram_scraper.py --hashtag dropshipping --max 100
```

**For Influencers:**
```bash
python prospect_finder/scrapers/instagram_scraper.py --hashtag entrepreneur --max 100
python prospect_finder/scrapers/instagram_scraper.py --hashtag hustler --max 100
```

### 3. Geographic Targeting
```bash
python prospect_finder/scrapers/instagram_scraper.py --location "Miami" --max 100
python prospect_finder/scrapers/instagram_scraper.py --location "Dubai" --max 100
```

## 📁 Project Structure

```
.
├── prospect_finder/
│   ├── config/
│   │   └── settings.py              # Configuration and scoring rules
│   ├── database/
│   │   └── models.py                # Database models
│   ├── scrapers/
│   │   ├── instagram_scraper.py     # Instagram prospect finder
│   │   └── twitter_scraper.py       # Twitter/X prospect finder
│   └── scoring/
│       └── lead_scorer.py           # Lead scoring algorithm
├── dashboard/
│   ├── static/
│   │   ├── css/dashboard.css        # Dashboard styling
│   │   └── js/dashboard.js          # Dashboard functionality
│   ├── templates/
│   │   └── index.html               # Dashboard HTML
│   └── app.py                       # Flask web application
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment variables template
└── PROSPECT_FINDER_README.md        # This file
```

## 🔧 Customization

### Change Follower Limits
Edit `prospect_finder/config/settings.py`:
```python
MAX_FOLLOWERS = 30000  # Change to your preference
MIN_POSTS_PER_WEEK = 7  # Minimum posting frequency
```

### Adjust Scoring Weights
Edit `prospect_finder/config/settings.py`:
```python
SCORING = {
    'base_score': 50,
    'priority_follow_bonus': 30,  # Adjust this
    'high_engagement_bonus': 20,
    'consistent_posting_bonus': 15,
}
```

### Add More Priority Accounts
Edit `prospect_finder/config/settings.py`:
```python
PRIORITY_FOLLOWS = [
    'andrew_tate',
    'sneako',
    'tristantate',
    'nickjfuentes',
    'your_account_here'  # Add more
]
```

### Modify Categorization
Edit `prospect_finder/scoring/lead_scorer.py` to change how prospects are categorized based on their bio keywords.

## 📤 Exporting Data

### Export to Excel

The dashboard allows you to export prospects to Excel:
1. Apply filters (platform, category, min score)
2. Click **"Export to Excel"** button
3. Downloads .xlsx file

### Export to Google Sheets

For shareable, cloud-based exports:
1. Set up Google Sheets integration ([Setup Guide](GOOGLE_SHEETS_SETUP.md))
2. Apply filters in dashboard
3. Click **"Export to Google Sheets"** button
4. Automatically creates and opens formatted spreadsheet
5. Get shareable link

**Benefits:**
- ✅ Beautifully formatted with color headers
- ✅ Publicly shareable (view-only)
- ✅ Opens automatically in browser
- ✅ Perfect for team collaboration
- ✅ Can share with specific people

Both exports include:
- Username and full name
- Follower count and engagement metrics
- Category and verification status
- Priority accounts they follow
- Profile URL for easy access
- Contact status and notes

## ⚙️ Advanced Usage

### Run Searches in Bulk
Create a script to run multiple searches:

```python
from prospect_finder.scrapers.instagram_scraper import InstagramProspectFinder

finder = InstagramProspectFinder()

# Search multiple hashtags
hashtags = ['entrepreneur', 'businesscoach', 'ecommerce', 'dropshipping']
for tag in hashtags:
    finder.search_by_hashtag(tag, max_results=100)
```

### Schedule Regular Searches
Use cron (Linux/Mac) or Task Scheduler (Windows) to run searches automatically:

```bash
# Run Instagram search daily at 9 AM
0 9 * * * cd /path/to/project && python prospect_finder/scrapers/instagram_scraper.py --hashtag entrepreneur --max 100
```

### Database Access
Access prospect data programmatically:

```python
from prospect_finder.database.models import get_session, Prospect

session = get_session()

# Get high-priority prospects
prospects = session.query(Prospect).filter(
    Prospect.priority_score >= 100
).all()

for p in prospects:
    print(f"{p.username}: {p.priority_score}")
```

## ⚠️ Important Notes

### Rate Limiting
- Instagram: ~30 requests per minute (built-in delays)
- Twitter: Rate limits handled automatically by API
- Don't run too many searches at once to avoid bans

### Instagram Login Issues
If Instagram blocks login:
1. Delete `instagram_session.json`
2. Use a different account
3. Wait 24 hours before trying again
4. Use a VPN if needed

### Twitter API Limits
- Free tier: Limited to 500 requests/month
- Basic tier ($100/mo): Suitable for regular use
- Consider Twitter scraping alternatives if needed

## 🎬 Next Steps

1. **Run Initial Searches**: Start with follower searches of priority accounts
2. **Review High-Priority Prospects**: Sort by score in dashboard
3. **Export to Your CRM**: Use Excel export to import into your outreach tool
4. **Set Up Regular Searches**: Schedule daily/weekly searches for fresh prospects
5. **Track Outreach**: Use dashboard to mark contacted prospects and track status

## 💡 Pro Tips

1. **Follow Priority Accounts First**: The tool finds more high-value prospects this way
2. **Search Followers, Not Hashtags**: Follower searches yield better quality matches
3. **Check Profiles Manually**: Always verify profile quality before reaching out
4. **Track Your Outreach**: Use the status system to avoid duplicate contacts
5. **Export Regularly**: Keep your CRM updated with fresh prospects

## 🆘 Troubleshooting

### "Login failed" error
- Check Instagram credentials in `.env`
- Try a different Instagram account
- Delete `instagram_session.json` and try again

### "No prospects found"
- Reduce filter strictness (lower MIN_POSTS_PER_WEEK)
- Try different search terms
- Increase MAX_FOLLOWERS if needed

### Dashboard not loading
- Make sure Flask is running: `python dashboard/app.py`
- Check port 5000 is not in use
- Run searches first to populate database

### Import errors
- Run: `pip install -r requirements.txt`
- Make sure you're in the project directory
- Use Python 3.8 or higher

## 📞 Support

For issues or questions about this tool, check:
1. This README
2. Code comments in individual files
3. Settings in `prospect_finder/config/settings.py`

---

**Ready to find your next podcast guests?** 🎙️

Start with: `python prospect_finder/scrapers/instagram_scraper.py --followers andrewtaterealnews --max 100`
