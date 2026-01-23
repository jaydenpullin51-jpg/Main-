# Marketing & Lead Generation Tools

This repository contains two powerful tools:

1. **🎙️ Podcast Prospect Finder** - Automated lead generation tool for finding podcast guests
2. **📈 Webinar Funnel Proposal Website** - Professional proposal site for Sam Harborne

---

## 🎙️ Podcast Prospect Finder

**An automated tool to find and manage podcast guest prospects for Tyson Hockley's Podcast.**

### What It Does
- Finds influencers, coaches, and brand owners on Instagram & Twitter/X
- Filters by follower count (under 30k), posting frequency (7+ per week)
- **PRIORITY**: Automatically boosts prospects who follow Andrew Tate, Sneako, Tristan Tate, Nick Fuentes
- Scores and ranks leads automatically
- Professional dashboard to manage outreach
- Export to Excel for CRM integration

### Quick Start

**1. Install dependencies:**
```bash
pip install -r requirements.txt
```

**2. Set up credentials:**
```bash
cp .env.example .env
# Edit .env and add your Instagram/Twitter API credentials
```

**3. Run the finder:**
```bash
python find_prospects.py
```

Or use the interactive CLI:
- Search Instagram by hashtag, location, or followers
- Search Twitter by keyword or followers
- Quick search (recommended) - searches priority accounts

**4. View results:**
```bash
python dashboard/app.py
# Open http://localhost:5000
```

### Features
- ✅ Multi-platform search (Instagram, Twitter/X)
- ✅ Smart lead scoring (0-150 points)
- ✅ Priority boosting for specific follows
- ✅ Beautiful web dashboard
- ✅ Excel export
- ✅ **Google Sheets export** (one-click, formatted, shareable)
- ✅ Contact tracking
- ✅ Auto-categorization (influencer, coach, ecom)

📖 **Full documentation:** [PROSPECT_FINDER_README.md](PROSPECT_FINDER_README.md)

---

## 📈 Webinar Funnel Proposal for Sam Harborne

A professional, high-converting website designed to pitch a monthly organic webinar funnel strategy to Sam Harborne for his video editing course/mentorship business.

## 🎯 Purpose

This website demonstrates how Sam can add **$72,000+ annually** by implementing a monthly webinar funnel alongside his existing high-ticket VSL, capturing the 80% of his audience that currently goes unmonetized.

## 📋 What's Included

- **Hero Section**: Eye-catching headline with the $72k+ value proposition
- **Example Free Work**: Showcases what Sam will receive (landing pages, email sequences, templates)
- **VSL Section**: Placeholder for your Video Sales Letter
- **Case Studies**: Sections ready for your proof/results
- **Strategic Pitch**: Complete breakdown of why this funnel works, including:
  - The core opportunity
  - Audience segmentation analysis
  - VSL vs Webinar comparison
  - The $997 mid-ticket strategy
  - Revenue projections based on Sam's actual Instagram metrics
  - Psychology and positioning

## 🚀 How to Use

### 1. Customize Your Content

**Add Your VSL:**
- Open `index.html`
- Find the section with class `vsl-placeholder` (around line 91)
- Replace the placeholder div with your video embed code

**Add Your Case Studies:**
- Find the `case-study-card` sections (around line 103)
- Replace placeholder content with:
  - Screenshots of results
  - Before/after metrics
  - Client testimonials
  - Revenue numbers

**Update Contact Information:**
- Scroll to the CTA section at the bottom
- Update the contact links/buttons with your actual booking or email links

### 2. Deploy the Website

**Option A: Simple Hosting (Netlify/Vercel)**
```bash
# Just drag and drop these files to Netlify or Vercel
- index.html
- styles.css
- script.js
```

**Option B: GitHub Pages**
```bash
# Already set up in this repo
# Just enable GitHub Pages in repository settings
```

**Option C: Custom Domain**
- Upload files to your web hosting via FTP/cPanel
- Point your domain to the hosting

### 3. View Locally

Simply open `index.html` in your web browser to preview the site.

## 🎨 Customization Guide

### Colors
Edit the CSS variables in `styles.css` (lines 11-24):
```css
:root {
    --primary-color: #6366f1;  /* Main brand color */
    --accent-color: #ec4899;   /* Accent highlights */
    /* etc... */
}
```

### Fonts
The site uses Inter font from Google Fonts. To change:
- Update the Google Fonts link in `index.html` (line 7)
- Update the font-family in `styles.css` (line 32)

### Content
All content is in `index.html` - search for these sections:
- `.hero` - Main headline
- `.free-work` - Example deliverables
- `.vsl-section` - Your video
- `.case-studies` - Proof/results
- `.strategy-section` - The main pitch content

## 📱 Features

- ✅ Fully responsive (mobile, tablet, desktop)
- ✅ Smooth scroll animations
- ✅ Professional gradient design
- ✅ Optimized for conversion
- ✅ Fast loading
- ✅ SEO-friendly structure
- ✅ Easy to customize

## 🔧 Technical Details

**Stack:**
- Pure HTML5
- CSS3 (with custom properties/variables)
- Vanilla JavaScript (no dependencies)

**Browser Support:**
- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## 📊 Content Strategy

The pitch follows a strategic flow:
1. **Hook** with the $72k+ annual revenue increase
2. **Show** example deliverables (builds trust)
3. **Explain** via VSL (your personality)
4. **Prove** with case studies (social proof)
5. **Educate** on the strategy (value-first)
6. **Close** with clear CTA

## 💡 Tips for Maximum Impact

1. **Add Real Numbers**: Update the case studies with actual client results
2. **Use Video**: The VSL section is crucial - make it personal
3. **Show Your Work**: Add screenshots of previous funnels you've built
4. **Test on Mobile**: Most of Sam's audience is Instagram-native (mobile users)
5. **Update Metrics**: If Sam's follower count changes, update the projections

## 📞 Next Steps

1. Add your VSL video
2. Insert your case studies
3. Add real screenshots/examples
4. Update the CTA buttons with your contact method
5. Deploy the site
6. Send the link to Sam

## 🎓 Why This Works

This isn't just a proposal - it's a **demonstration of your skill**. By showing Sam exactly what he'll get (with real examples), you're proving you can deliver before he even says yes.

---

**Ready to send to Sam?** Make sure you've:
- [ ] Added your VSL
- [ ] Included case studies
- [ ] Updated contact CTAs
- [ ] Tested on mobile
- [ ] Checked all links work

Good luck! 🚀
