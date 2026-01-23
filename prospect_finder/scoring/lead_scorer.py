import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import SCORING, PRIORITY_FOLLOWS, MAX_FOLLOWERS

class LeadScorer:
    """Calculate priority scores for prospects based on multiple criteria"""

    def __init__(self):
        self.scoring = SCORING
        self.priority_follows = [f.lower() for f in PRIORITY_FOLLOWS]

    def calculate_score(self, prospect_data):
        """
        Calculate a priority score for a prospect

        Args:
            prospect_data (dict): Dictionary containing prospect information
                - follower_count
                - posts_per_week
                - engagement_rate
                - follows_priority_accounts (list)
                - is_verified
                - is_business_account

        Returns:
            int: Priority score (0-150)
        """
        score = self.scoring['base_score']

        # Check follower count (must be under 30k)
        if prospect_data.get('follower_count', 0) > MAX_FOLLOWERS:
            return 0  # Disqualified

        # High engagement bonus
        engagement_rate = prospect_data.get('engagement_rate', 0)
        if engagement_rate >= 5.0:
            score += self.scoring['high_engagement_bonus']
        elif engagement_rate >= 3.0:
            score += self.scoring['high_engagement_bonus'] // 2

        # Consistent posting bonus
        posts_per_week = prospect_data.get('posts_per_week', 0)
        if posts_per_week >= 10:
            score += self.scoring['consistent_posting_bonus']
        elif posts_per_week >= 7:
            score += self.scoring['consistent_posting_bonus'] // 2

        # PRIORITY BONUS - Follows priority accounts
        follows_priority = prospect_data.get('follows_priority_accounts', [])
        if follows_priority:
            # Award bonus for each priority account they follow
            num_priority_follows = len(follows_priority)
            score += self.scoring['priority_follow_bonus'] * num_priority_follows

        # Verified account bonus
        if prospect_data.get('is_verified', False):
            score += self.scoring['verified_account_bonus']

        # Business account bonus
        if prospect_data.get('is_business_account', False):
            score += self.scoring['business_account_bonus']

        return min(score, 150)  # Cap at 150

    def categorize_prospect(self, bio, username, full_name):
        """
        Categorize a prospect based on their bio and profile

        Returns:
            str: Category (influencer, information_product_coach, ecom_or_brand_owner)
        """
        bio_lower = (bio or '').lower()
        username_lower = (username or '').lower()
        name_lower = (full_name or '').lower()

        combined_text = f"{bio_lower} {username_lower} {name_lower}"

        # Information product / Coach keywords
        coach_keywords = [
            'coach', 'mentor', 'course', 'program', 'training',
            'teach', 'consulting', 'consultant', 'expert', 'mastermind',
            'academy', 'certification', 'strategy', 'blueprint', 'system',
            'transformation', 'results', 'scale', 'growth', 'mindset'
        ]

        # Ecom / Brand keywords
        ecom_keywords = [
            'shop', 'store', 'brand', 'clothing', 'apparel', 'merch',
            'product', 'ecommerce', 'e-commerce', 'dropship', 'retail',
            'fashion', 'jewelry', 'beauty', 'cosmetics', 'supplement',
            'fitness', 'gym', 'nutrition', 'ceo', 'founder', 'owner'
        ]

        # Influencer keywords
        influencer_keywords = [
            'influencer', 'creator', 'content', 'lifestyle', 'vlog',
            'social media', 'personality', 'entrepreneur', 'business owner'
        ]

        # Count matches
        coach_score = sum(1 for keyword in coach_keywords if keyword in combined_text)
        ecom_score = sum(1 for keyword in ecom_keywords if keyword in combined_text)
        influencer_score = sum(1 for keyword in influencer_keywords if keyword in combined_text)

        # Determine category
        if coach_score >= ecom_score and coach_score >= influencer_score and coach_score > 0:
            return 'information_product_coach'
        elif ecom_score >= influencer_score and ecom_score > 0:
            return 'ecom_or_brand_owner'
        elif influencer_score > 0:
            return 'influencer'
        else:
            # Default to influencer if no clear category
            return 'influencer'

    def rank_prospects(self, prospects):
        """
        Rank a list of prospects by their priority score

        Args:
            prospects (list): List of prospect dictionaries

        Returns:
            list: Sorted list of prospects (highest score first)
        """
        return sorted(prospects, key=lambda p: p.get('priority_score', 0), reverse=True)
