import os
from dotenv import load_dotenv

load_dotenv()

# Social Media API Credentials
INSTAGRAM_USERNAME = os.getenv('INSTAGRAM_USERNAME', '')
INSTAGRAM_PASSWORD = os.getenv('INSTAGRAM_PASSWORD', '')

TWITTER_API_KEY = os.getenv('TWITTER_API_KEY', '')
TWITTER_API_SECRET = os.getenv('TWITTER_API_SECRET', '')
TWITTER_ACCESS_TOKEN = os.getenv('TWITTER_ACCESS_TOKEN', '')
TWITTER_ACCESS_SECRET = os.getenv('TWITTER_ACCESS_SECRET', '')
TWITTER_BEARER_TOKEN = os.getenv('TWITTER_BEARER_TOKEN', '')

# Prospect Criteria
MAX_FOLLOWERS = 30000
MIN_POSTS_PER_WEEK = 7

# Priority Follows - Higher priority if prospects follow these accounts
PRIORITY_FOLLOWS = [
    'andrew_tate',
    'andrewtaterealnews',
    'cobratate',
    'sneako',
    'tristantate',
    'nickjfuentes'
]

# Lead Categories
CATEGORIES = {
    'INFLUENCER': 'influencer',
    'COACH': 'information_product_coach',
    'ECOM': 'ecom_or_brand_owner'
}

# Scoring System
SCORING = {
    'base_score': 50,
    'high_engagement_bonus': 20,  # High engagement rate
    'consistent_posting_bonus': 15,  # Posts 10+ times/week
    'priority_follow_bonus': 30,  # Follows priority accounts
    'verified_account_bonus': 10,
    'business_account_bonus': 10
}

# Database
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///prospects.db')

# Rate Limiting
REQUESTS_PER_MINUTE = 30
REQUESTS_PER_HOUR = 500
