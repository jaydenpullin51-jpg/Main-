import sys
import os
from datetime import datetime, timedelta
import time

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import (
    TWITTER_API_KEY, TWITTER_API_SECRET,
    TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_SECRET,
    TWITTER_BEARER_TOKEN,
    MAX_FOLLOWERS, MIN_POSTS_PER_WEEK, PRIORITY_FOLLOWS
)
from database.models import Prospect, SearchLog, get_session
from scoring.lead_scorer import LeadScorer

try:
    import tweepy
except ImportError:
    print("Warning: tweepy not installed. Run: pip install -r requirements.txt")
    tweepy = None

class TwitterProspectFinder:
    """Find prospects on Twitter/X based on specific criteria"""

    def __init__(self):
        self.api = None
        self.client = None
        self.scorer = LeadScorer()
        self.session = get_session()

        if not TWITTER_BEARER_TOKEN:
            print("Warning: Twitter API credentials not set. Add them to .env file")

    def authenticate(self):
        """Authenticate with Twitter API"""
        if not tweepy:
            raise ImportError("tweepy not installed")

        try:
            # Twitter API v2 client
            self.client = tweepy.Client(
                bearer_token=TWITTER_BEARER_TOKEN,
                consumer_key=TWITTER_API_KEY,
                consumer_secret=TWITTER_API_SECRET,
                access_token=TWITTER_ACCESS_TOKEN,
                access_token_secret=TWITTER_ACCESS_SECRET,
                wait_on_rate_limit=True
            )

            print("Successfully authenticated with Twitter API")

        except Exception as e:
            print(f"Twitter authentication failed: {e}")
            raise

    def search_by_keyword(self, keyword, max_results=100):
        """
        Search for prospects using a keyword

        Args:
            keyword (str): Keyword to search for
            max_results (int): Maximum number of prospects to find

        Returns:
            list: List of qualified prospects
        """
        if not self.client:
            self.authenticate()

        print(f"\nSearching Twitter for: {keyword}")
        prospects = []
        processed_users = set()

        try:
            # Search recent tweets
            query = f"{keyword} -is:retweet lang:en"
            tweets = self.client.search_recent_tweets(
                query=query,
                max_results=min(max_results, 100),
                tweet_fields=['created_at', 'public_metrics', 'author_id'],
                expansions=['author_id'],
                user_fields=['id', 'name', 'username', 'description', 'public_metrics', 'verified', 'profile_image_url', 'url']
            )

            if not tweets.data:
                print(f"No tweets found for keyword: {keyword}")
                return prospects

            # Process users
            users = {user.id: user for user in tweets.includes['users']}

            for tweet in tweets.data:
                user = users.get(tweet.author_id)
                if not user or user.id in processed_users:
                    continue

                processed_users.add(user.id)
                prospect = self._process_user(user)

                if prospect:
                    prospects.append(prospect)
                    print(f"✓ Found: @{prospect['username']} (Score: {prospect['priority_score']})")

                time.sleep(1)  # Rate limiting

        except Exception as e:
            print(f"Error searching Twitter for {keyword}: {e}")

        self._log_search('twitter', f'keyword:{keyword}', len(prospects))
        return prospects

    def search_followers_of_account(self, target_username, max_results=100):
        """
        Search followers of a specific Twitter account

        Args:
            target_username (str): Username to get followers from
            max_results (int): Maximum number of prospects to find

        Returns:
            list: List of qualified prospects
        """
        if not self.client:
            self.authenticate()

        print(f"\nSearching Twitter followers of: @{target_username}")
        prospects = []

        try:
            # Get user ID
            user = self.client.get_user(username=target_username)
            if not user.data:
                print(f"User not found: @{target_username}")
                return prospects

            user_id = user.data.id

            # Get followers
            followers = self.client.get_users_followers(
                id=user_id,
                max_results=min(max_results, 1000),
                user_fields=['id', 'name', 'username', 'description', 'public_metrics', 'verified', 'profile_image_url', 'url']
            )

            if not followers.data:
                print(f"No followers found for @{target_username}")
                return prospects

            for user in followers.data:
                prospect = self._process_user(user)

                if prospect:
                    prospects.append(prospect)
                    print(f"✓ Found: @{prospect['username']} (Score: {prospect['priority_score']})")

                time.sleep(1)

        except Exception as e:
            print(f"Error searching followers of @{target_username}: {e}")

        self._log_search('twitter', f'followers:{target_username}', len(prospects))
        return prospects

    def _process_user(self, user):
        """
        Process a Twitter user and determine if they're a qualified prospect

        Args:
            user: User object from Twitter API

        Returns:
            dict: Prospect data or None if not qualified
        """
        try:
            metrics = user.public_metrics
            follower_count = metrics['followers_count']
            tweet_count = metrics['tweet_count']

            # Filter: Must have under 30k followers
            if follower_count > MAX_FOLLOWERS or follower_count < 500:
                return None

            # Get recent tweets to calculate posting frequency
            try:
                tweets = self.client.get_users_tweets(
                    id=user.id,
                    max_results=100,
                    tweet_fields=['created_at', 'public_metrics']
                )

                if not tweets.data:
                    return None

                # Calculate tweets per week
                now = datetime.now(tweets.data[0].created_at.tzinfo)
                one_week_ago = now - timedelta(days=7)
                recent_tweets = [t for t in tweets.data if t.created_at >= one_week_ago]
                posts_per_week = len(recent_tweets)

                # Filter: Must post 7+ times per week
                if posts_per_week < MIN_POSTS_PER_WEEK:
                    return None

                # Calculate engagement rate
                total_engagement = sum(
                    t.public_metrics['like_count'] +
                    t.public_metrics['retweet_count'] +
                    t.public_metrics['reply_count']
                    for t in tweets.data[:20]
                )
                avg_engagement = total_engagement / 20
                engagement_rate = (avg_engagement / follower_count) * 100 if follower_count > 0 else 0

            except Exception as e:
                print(f"Error getting tweets for @{user.username}: {e}")
                posts_per_week = 0
                engagement_rate = 0

            # Check if they follow priority accounts
            follows_priority = self._check_priority_follows(user.id)

            # Categorize prospect
            category = self.scorer.categorize_prospect(
                user.description or '',
                user.username,
                user.name or ''
            )

            # Calculate priority score
            prospect_data = {
                'follower_count': follower_count,
                'posts_per_week': posts_per_week,
                'engagement_rate': engagement_rate,
                'follows_priority_accounts': follows_priority,
                'is_verified': user.verified or False,
                'is_business_account': False  # Twitter API doesn't expose this
            }
            priority_score = self.scorer.calculate_score(prospect_data)

            # Create prospect object
            prospect = {
                'username': user.username,
                'platform': 'twitter',
                'full_name': user.name or '',
                'bio': user.description or '',
                'follower_count': follower_count,
                'following_count': metrics['following_count'],
                'post_count': tweet_count,
                'posts_per_week': posts_per_week,
                'engagement_rate': round(engagement_rate, 2),
                'category': category,
                'is_verified': user.verified or False,
                'is_business_account': False,
                'follows_priority_accounts': follows_priority,
                'priority_score': priority_score,
                'email': '',
                'website': user.url or '',
                'profile_url': f"https://twitter.com/{user.username}",
                'profile_picture_url': user.profile_image_url or ''
            }

            # Save to database
            self._save_prospect(prospect)

            return prospect

        except Exception as e:
            print(f"Error processing Twitter user: {e}")
            return None

    def _check_priority_follows(self, user_id):
        """
        Check if a user follows any of the priority accounts

        Args:
            user_id: Twitter user ID

        Returns:
            list: List of priority accounts they follow
        """
        follows_priority = []

        try:
            # Get accounts the user is following
            following = self.client.get_users_following(
                id=user_id,
                max_results=1000,
                user_fields=['username']
            )

            if not following.data:
                return follows_priority

            for followed_user in following.data:
                username = followed_user.username.lower()
                if username in [p.lower() for p in PRIORITY_FOLLOWS]:
                    follows_priority.append(username)

        except Exception as e:
            print(f"Could not check priority follows: {e}")

        return follows_priority

    def _save_prospect(self, prospect_data):
        """Save prospect to database"""
        try:
            existing = self.session.query(Prospect).filter_by(
                username=prospect_data['username'],
                platform='twitter'
            ).first()

            if existing:
                for key, value in prospect_data.items():
                    setattr(existing, key, value)
                existing.last_updated = datetime.utcnow()
            else:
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

    parser = argparse.ArgumentParser(description='Find Twitter prospects for podcast')
    parser.add_argument('--keyword', type=str, help='Search by keyword')
    parser.add_argument('--followers', type=str, help='Search followers of this account')
    parser.add_argument('--max', type=int, default=100, help='Maximum results')

    args = parser.parse_args()

    finder = TwitterProspectFinder()

    if args.keyword:
        prospects = finder.search_by_keyword(args.keyword, args.max)
    elif args.followers:
        prospects = finder.search_followers_of_account(args.followers, args.max)
    else:
        print("Please specify --keyword or --followers")
        exit(1)

    print(f"\n✓ Found {len(prospects)} qualified prospects")
    print("Run the dashboard to view and export results: python dashboard/app.py")
