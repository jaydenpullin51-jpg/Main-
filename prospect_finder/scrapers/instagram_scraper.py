import sys
import os
from datetime import datetime, timedelta
import time
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import (
    INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD,
    MAX_FOLLOWERS, MIN_POSTS_PER_WEEK, PRIORITY_FOLLOWS
)
from database.models import Prospect, SearchLog, get_session
from scoring.lead_scorer import LeadScorer

try:
    from instagrapi import Client
    from instagrapi.exceptions import LoginRequired, PleaseWaitFewMinutes, ChallengeRequired
except ImportError:
    print("Warning: instagrapi not installed. Run: pip install -r requirements.txt")
    Client = None

class InstagramProspectFinder:
    """Find prospects on Instagram based on specific criteria"""

    def __init__(self, username=None, password=None):
        self.username = username or INSTAGRAM_USERNAME
        self.password = password or INSTAGRAM_PASSWORD
        self.client = None
        self.scorer = LeadScorer()
        self.session = get_session()

        if not self.username or not self.password:
            print("Warning: Instagram credentials not set. Add them to .env file")

    def login(self):
        """Login to Instagram"""
        if not Client:
            raise ImportError("instagrapi not installed")

        self.client = Client()
        self.client.delay_range = [2, 4]  # Delay between requests to avoid rate limiting

        try:
            # Try to load session
            if os.path.exists('instagram_session.json'):
                self.client.load_settings('instagram_session.json')
                print("Loaded existing Instagram session")
            else:
                print("Logging in to Instagram...")
                self.client.login(self.username, self.password)
                self.client.dump_settings('instagram_session.json')
                print("Successfully logged in to Instagram")

        except Exception as e:
            print(f"Login failed: {e}")
            print("Trying fresh login...")
            self.client.login(self.username, self.password)
            self.client.dump_settings('instagram_session.json')

    def search_by_hashtag(self, hashtag, max_results=100):
        """
        Search for prospects using a hashtag

        Args:
            hashtag (str): Hashtag to search (without #)
            max_results (int): Maximum number of prospects to find

        Returns:
            list: List of qualified prospects
        """
        if not self.client:
            self.login()

        print(f"\nSearching hashtag: #{hashtag}")
        prospects = []

        try:
            medias = self.client.hashtag_medias_recent(hashtag, amount=max_results)

            unique_users = set()
            for media in medias:
                user_id = media.user.pk
                if user_id not in unique_users:
                    unique_users.add(user_id)
                    user_info = self.client.user_info(user_id)
                    prospect = self._process_user(user_info)

                    if prospect:
                        prospects.append(prospect)
                        print(f"✓ Found: @{prospect['username']} (Score: {prospect['priority_score']})")

                    time.sleep(2)  # Rate limiting

        except Exception as e:
            print(f"Error searching hashtag {hashtag}: {e}")

        # Log search
        self._log_search('instagram', f'hashtag:{hashtag}', len(prospects))

        return prospects

    def search_by_location(self, location_name, max_results=50):
        """
        Search for prospects in a specific location

        Args:
            location_name (str): Location to search
            max_results (int): Maximum number of prospects to find

        Returns:
            list: List of qualified prospects
        """
        if not self.client:
            self.login()

        print(f"\nSearching location: {location_name}")
        prospects = []

        try:
            locations = self.client.location_search(location_name)
            if not locations:
                print(f"No locations found for: {location_name}")
                return prospects

            location = locations[0]
            medias = self.client.location_medias_recent(location.pk, amount=max_results)

            unique_users = set()
            for media in medias:
                user_id = media.user.pk
                if user_id not in unique_users:
                    unique_users.add(user_id)
                    user_info = self.client.user_info(user_id)
                    prospect = self._process_user(user_info)

                    if prospect:
                        prospects.append(prospect)
                        print(f"✓ Found: @{prospect['username']} (Score: {prospect['priority_score']})")

                    time.sleep(2)

        except Exception as e:
            print(f"Error searching location {location_name}: {e}")

        self._log_search('instagram', f'location:{location_name}', len(prospects))
        return prospects

    def search_followers_of_account(self, target_username, max_results=100):
        """
        Search followers of a specific account

        Args:
            target_username (str): Username to get followers from
            max_results (int): Maximum number of prospects to find

        Returns:
            list: List of qualified prospects
        """
        if not self.client:
            self.login()

        print(f"\nSearching followers of: @{target_username}")
        prospects = []

        try:
            user_id = self.client.user_id_from_username(target_username)
            followers = self.client.user_followers(user_id, amount=max_results)

            for user_id, user_info in followers.items():
                prospect = self._process_user(user_info)

                if prospect:
                    prospects.append(prospect)
                    print(f"✓ Found: @{prospect['username']} (Score: {prospect['priority_score']})")

                time.sleep(2)

        except Exception as e:
            print(f"Error searching followers of {target_username}: {e}")

        self._log_search('instagram', f'followers:{target_username}', len(prospects))
        return prospects

    def _process_user(self, user_info):
        """
        Process a user and determine if they're a qualified prospect

        Args:
            user_info: User information from Instagram API

        Returns:
            dict: Prospect data or None if not qualified
        """
        try:
            follower_count = user_info.follower_count
            media_count = user_info.media_count

            # Filter: Must have under 30k followers
            if follower_count > MAX_FOLLOWERS or follower_count < 1000:
                return None

            # Get recent posts to calculate posting frequency
            try:
                medias = self.client.user_medias(user_info.pk, amount=50)
                if not medias:
                    return None

                # Calculate posts per week
                now = datetime.now()
                one_week_ago = now - timedelta(days=7)
                recent_posts = [m for m in medias if m.taken_at >= one_week_ago]
                posts_per_week = len(recent_posts)

                # Filter: Must post 7+ times per week
                if posts_per_week < MIN_POSTS_PER_WEEK:
                    return None

                # Calculate engagement rate
                total_likes = sum(m.like_count for m in medias[:20])
                total_comments = sum(m.comment_count for m in medias[:20])
                avg_engagement = (total_likes + total_comments) / 20
                engagement_rate = (avg_engagement / follower_count) * 100 if follower_count > 0 else 0

            except Exception as e:
                print(f"Error getting media for @{user_info.username}: {e}")
                posts_per_week = 0
                engagement_rate = 0

            # Check if they follow priority accounts
            follows_priority = self._check_priority_follows(user_info.pk)

            # Categorize prospect
            category = self.scorer.categorize_prospect(
                user_info.biography or '',
                user_info.username,
                user_info.full_name or ''
            )

            # Calculate priority score
            prospect_data = {
                'follower_count': follower_count,
                'posts_per_week': posts_per_week,
                'engagement_rate': engagement_rate,
                'follows_priority_accounts': follows_priority,
                'is_verified': user_info.is_verified,
                'is_business_account': user_info.is_business
            }
            priority_score = self.scorer.calculate_score(prospect_data)

            # Create prospect object
            prospect = {
                'username': user_info.username,
                'platform': 'instagram',
                'full_name': user_info.full_name or '',
                'bio': user_info.biography or '',
                'follower_count': follower_count,
                'following_count': user_info.following_count,
                'post_count': media_count,
                'posts_per_week': posts_per_week,
                'engagement_rate': round(engagement_rate, 2),
                'category': category,
                'is_verified': user_info.is_verified,
                'is_business_account': user_info.is_business,
                'follows_priority_accounts': follows_priority,
                'priority_score': priority_score,
                'email': user_info.public_email or '',
                'website': user_info.external_url or '',
                'profile_url': f"https://instagram.com/{user_info.username}",
                'profile_picture_url': user_info.profile_pic_url
            }

            # Save to database
            self._save_prospect(prospect)

            return prospect

        except Exception as e:
            print(f"Error processing user: {e}")
            return None

    def _check_priority_follows(self, user_id):
        """
        Check if a user follows any of the priority accounts

        Args:
            user_id: Instagram user ID

        Returns:
            list: List of priority accounts they follow
        """
        follows_priority = []

        try:
            following = self.client.user_following(user_id, amount=500)

            for followed_id, followed_user in following.items():
                username = followed_user.username.lower()
                if username in [p.lower() for p in PRIORITY_FOLLOWS]:
                    follows_priority.append(username)

        except Exception as e:
            print(f"Could not check priority follows: {e}")

        return follows_priority

    def _save_prospect(self, prospect_data):
        """Save prospect to database"""
        try:
            # Check if prospect already exists
            existing = self.session.query(Prospect).filter_by(
                username=prospect_data['username'],
                platform='instagram'
            ).first()

            if existing:
                # Update existing prospect
                for key, value in prospect_data.items():
                    setattr(existing, key, value)
                existing.last_updated = datetime.utcnow()
            else:
                # Create new prospect
                prospect = Prospect(**prospect_data)
                self.session.add(prospect)

            self.session.commit()

        except Exception as e:
            print(f"Error saving prospect to database: {e}")
            self.session.rollback()

    def _log_search(self, platform, query, results_found):
        """Log search to database"""
        try:
            log = SearchLog(
                platform=platform,
                search_query=query,
                results_found=results_found
            )
            self.session.add(log)
            self.session.commit()
        except Exception as e:
            print(f"Error logging search: {e}")
            self.session.rollback()


# Command-line interface
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Find Instagram prospects for podcast')
    parser.add_argument('--hashtag', type=str, help='Search by hashtag')
    parser.add_argument('--location', type=str, help='Search by location')
    parser.add_argument('--followers', type=str, help='Search followers of this account')
    parser.add_argument('--max', type=int, default=100, help='Maximum results')

    args = parser.parse_args()

    finder = InstagramProspectFinder()

    if args.hashtag:
        prospects = finder.search_by_hashtag(args.hashtag, args.max)
    elif args.location:
        prospects = finder.search_by_location(args.location, args.max)
    elif args.followers:
        prospects = finder.search_followers_of_account(args.followers, args.max)
    else:
        print("Please specify --hashtag, --location, or --followers")
        exit(1)

    print(f"\n✓ Found {len(prospects)} qualified prospects")
    print("Run the dashboard to view and export results: python dashboard/app.py")
