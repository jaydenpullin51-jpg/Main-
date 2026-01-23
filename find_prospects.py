#!/usr/bin/env python3
"""
Simple command-line tool to find podcast prospects
"""

import sys
import os
from prospect_finder.scrapers.instagram_scraper import InstagramProspectFinder
from prospect_finder.scrapers.twitter_scraper import TwitterProspectFinder

def print_banner():
    print("\n" + "="*60)
    print("🎙️  PODCAST PROSPECT FINDER")
    print("    Find guests for Tyson Hockley's Podcast")
    print("="*60 + "\n")

def print_menu():
    print("Select search type:")
    print("\n📱 INSTAGRAM:")
    print("  1. Search by hashtag")
    print("  2. Search by location")
    print("  3. Search followers of an account")
    print("\n🐦 TWITTER/X:")
    print("  4. Search by keyword")
    print("  5. Search followers of an account")
    print("\n💡 RECOMMENDED:")
    print("  6. Quick search (followers of priority accounts)")
    print("\n  0. Exit")
    print()

def quick_search():
    """Search followers of priority accounts (highest priority prospects)"""
    print("\n🔍 Running quick search on priority accounts...")
    print("This will find prospects who follow Andrew Tate, Sneako, etc.\n")

    priority_accounts = [
        'andrewtaterealnews',
        'cobratate',
        'sneako'
    ]

    finder = InstagramProspectFinder()

    all_prospects = []
    for account in priority_accounts:
        print(f"\n→ Searching followers of @{account}...")
        prospects = finder.search_followers_of_account(account, max_results=50)
        all_prospects.extend(prospects)

    print(f"\n✓ Quick search complete!")
    print(f"✓ Found {len(all_prospects)} total prospects")
    print("\nRun the dashboard to view results: python dashboard/app.py")

def instagram_hashtag():
    """Search Instagram by hashtag"""
    print("\n📱 Instagram Hashtag Search")
    hashtag = input("Enter hashtag (without #): ").strip()
    max_results = input("Max results (default 100): ").strip() or "100"

    finder = InstagramProspectFinder()
    prospects = finder.search_by_hashtag(hashtag, int(max_results))

    print(f"\n✓ Found {len(prospects)} prospects")
    print("Run the dashboard to view results: python dashboard/app.py")

def instagram_location():
    """Search Instagram by location"""
    print("\n📱 Instagram Location Search")
    location = input("Enter location (e.g. 'Los Angeles'): ").strip()
    max_results = input("Max results (default 50): ").strip() or "50"

    finder = InstagramProspectFinder()
    prospects = finder.search_by_location(location, int(max_results))

    print(f"\n✓ Found {len(prospects)} prospects")
    print("Run the dashboard to view results: python dashboard/app.py")

def instagram_followers():
    """Search Instagram followers"""
    print("\n📱 Instagram Follower Search")
    username = input("Enter username to search followers of: ").strip()
    max_results = input("Max results (default 100): ").strip() or "100"

    finder = InstagramProspectFinder()
    prospects = finder.search_followers_of_account(username, int(max_results))

    print(f"\n✓ Found {len(prospects)} prospects")
    print("Run the dashboard to view results: python dashboard/app.py")

def twitter_keyword():
    """Search Twitter by keyword"""
    print("\n🐦 Twitter Keyword Search")
    keyword = input("Enter keyword: ").strip()
    max_results = input("Max results (default 100): ").strip() or "100"

    finder = TwitterProspectFinder()
    prospects = finder.search_by_keyword(keyword, int(max_results))

    print(f"\n✓ Found {len(prospects)} prospects")
    print("Run the dashboard to view results: python dashboard/app.py")

def twitter_followers():
    """Search Twitter followers"""
    print("\n🐦 Twitter Follower Search")
    username = input("Enter username to search followers of: ").strip()
    max_results = input("Max results (default 100): ").strip() or "100"

    finder = TwitterProspectFinder()
    prospects = finder.search_followers_of_account(username, int(max_results))

    print(f"\n✓ Found {len(prospects)} prospects")
    print("Run the dashboard to view results: python dashboard/app.py")

def main():
    print_banner()

    # Check for .env file
    if not os.path.exists('.env'):
        print("⚠️  WARNING: .env file not found!")
        print("Copy .env.example to .env and add your API credentials")
        print()
        response = input("Continue anyway? (y/n): ").strip().lower()
        if response != 'y':
            return

    while True:
        print_menu()
        choice = input("Enter your choice (0-6): ").strip()

        try:
            if choice == '0':
                print("\n👋 Goodbye!")
                break
            elif choice == '1':
                instagram_hashtag()
            elif choice == '2':
                instagram_location()
            elif choice == '3':
                instagram_followers()
            elif choice == '4':
                twitter_keyword()
            elif choice == '5':
                twitter_followers()
            elif choice == '6':
                quick_search()
            else:
                print("\n❌ Invalid choice. Please try again.")

            print("\n" + "-"*60 + "\n")

        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("\nPlease check your API credentials in .env file")
            print()

if __name__ == "__main__":
    main()
