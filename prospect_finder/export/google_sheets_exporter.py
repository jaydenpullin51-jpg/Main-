import sys
import os
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.models import Prospect, get_session

try:
    import gspread
    from google.oauth2.service_account import Credentials
except ImportError:
    print("Warning: gspread not installed. Run: pip install -r requirements.txt")
    gspread = None

class GoogleSheetsExporter:
    """Export prospects to Google Sheets"""

    def __init__(self, credentials_file='google_credentials.json'):
        """
        Initialize Google Sheets exporter

        Args:
            credentials_file (str): Path to Google service account credentials JSON
        """
        self.credentials_file = credentials_file
        self.client = None

        if not os.path.exists(credentials_file):
            print(f"Warning: {credentials_file} not found")
            print("Follow the setup guide to create Google Sheets credentials")
        else:
            self._authenticate()

    def _authenticate(self):
        """Authenticate with Google Sheets API"""
        if not gspread:
            raise ImportError("gspread not installed")

        try:
            # Define the scope
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]

            # Authenticate
            creds = Credentials.from_service_account_file(
                self.credentials_file,
                scopes=scope
            )
            self.client = gspread.authorize(creds)
            print("✓ Successfully authenticated with Google Sheets")

        except Exception as e:
            print(f"Error authenticating with Google Sheets: {e}")
            raise

    def export_prospects(self, spreadsheet_name=None, platform='all', min_score=0):
        """
        Export prospects to Google Sheets

        Args:
            spreadsheet_name (str): Name of the spreadsheet (creates new if not exists)
            platform (str): Filter by platform (instagram, twitter, or all)
            min_score (int): Minimum priority score to export

        Returns:
            str: URL of the created/updated spreadsheet
        """
        if not self.client:
            raise Exception("Not authenticated. Check your credentials file.")

        session = get_session()

        # Build query
        query = session.query(Prospect)

        if platform != 'all':
            query = query.filter(Prospect.platform == platform)

        if min_score > 0:
            query = query.filter(Prospect.priority_score >= min_score)

        query = query.order_by(Prospect.priority_score.desc())
        prospects = query.all()

        if not prospects:
            print("No prospects found matching criteria")
            return None

        # Generate spreadsheet name if not provided
        if not spreadsheet_name:
            spreadsheet_name = f"Podcast Prospects - {datetime.now().strftime('%Y-%m-%d %H:%M')}"

        # Create or open spreadsheet
        try:
            spreadsheet = self.client.open(spreadsheet_name)
            worksheet = spreadsheet.sheet1
            worksheet.clear()
            print(f"✓ Opened existing spreadsheet: {spreadsheet_name}")
        except gspread.SpreadsheetNotFound:
            spreadsheet = self.client.create(spreadsheet_name)
            worksheet = spreadsheet.sheet1
            print(f"✓ Created new spreadsheet: {spreadsheet_name}")

        # Make spreadsheet publicly accessible (view only)
        spreadsheet.share('', perm_type='anyone', role='reader')

        # Prepare header
        headers = [
            'Priority Score',
            'Username',
            'Full Name',
            'Platform',
            'Followers',
            'Posts/Week',
            'Engagement Rate',
            'Category',
            'Verified',
            'Follows Priority Accounts',
            'Profile URL',
            'Email',
            'Website',
            'Bio',
            'Status',
            'Contacted',
            'Notes'
        ]

        # Prepare data
        data = [headers]

        for p in prospects:
            row = [
                p.priority_score or 0,
                p.username or '',
                p.full_name or '',
                p.platform or '',
                p.follower_count or 0,
                p.posts_per_week or 0,
                f"{p.engagement_rate or 0}%",
                self._format_category(p.category),
                'Yes' if p.is_verified else 'No',
                ', '.join(p.follows_priority_accounts or []),
                p.profile_url or '',
                p.email or '',
                p.website or '',
                p.bio or '',
                p.status or 'new',
                'Yes' if p.contacted else 'No',
                p.notes or ''
            ]
            data.append(row)

        # Write data to sheet
        worksheet.update('A1', data)

        # Format the sheet
        self._format_sheet(worksheet, len(data))

        session.close()

        print(f"\n✓ Exported {len(prospects)} prospects to Google Sheets")
        print(f"✓ Spreadsheet URL: {spreadsheet.url}")

        return spreadsheet.url

    def _format_sheet(self, worksheet, num_rows):
        """Apply formatting to the Google Sheet"""
        try:
            # Format header row
            worksheet.format('A1:Q1', {
                'backgroundColor': {
                    'red': 0.4,
                    'green': 0.48,
                    'blue': 0.94
                },
                'textFormat': {
                    'bold': True,
                    'foregroundColor': {
                        'red': 1.0,
                        'green': 1.0,
                        'blue': 1.0
                    }
                },
                'horizontalAlignment': 'CENTER'
            })

            # Freeze header row
            worksheet.freeze(rows=1)

            # Set column widths
            worksheet.set_column_widths([
                ('A', 120),  # Priority Score
                ('B', 150),  # Username
                ('C', 180),  # Full Name
                ('D', 100),  # Platform
                ('E', 100),  # Followers
                ('F', 100),  # Posts/Week
                ('G', 130),  # Engagement
                ('H', 150),  # Category
                ('I', 80),   # Verified
                ('J', 250),  # Priority Follows
                ('K', 300),  # Profile URL
                ('L', 200),  # Email
                ('M', 200),  # Website
                ('N', 400),  # Bio
                ('O', 100),  # Status
                ('P', 100),  # Contacted
                ('Q', 300),  # Notes
            ])

            # Format priority score column with conditional formatting
            # High priority (100+) = green
            worksheet.format(f'A2:A{num_rows}', {
                'horizontalAlignment': 'CENTER',
                'textFormat': {'bold': True}
            })

            print("✓ Applied formatting to spreadsheet")

        except Exception as e:
            print(f"Note: Could not apply full formatting: {e}")

    def _format_category(self, category):
        """Format category name for display"""
        names = {
            'influencer': 'Influencer',
            'information_product_coach': 'Coach',
            'ecom_or_brand_owner': 'Ecom/Brand'
        }
        return names.get(category, category or '')

    def share_with_email(self, spreadsheet_name, email, role='writer'):
        """
        Share a spreadsheet with a specific email address

        Args:
            spreadsheet_name (str): Name of the spreadsheet
            email (str): Email address to share with
            role (str): Permission level ('reader', 'writer', or 'owner')
        """
        if not self.client:
            raise Exception("Not authenticated. Check your credentials file.")

        try:
            spreadsheet = self.client.open(spreadsheet_name)
            spreadsheet.share(email, perm_type='user', role=role)
            print(f"✓ Shared spreadsheet with {email} as {role}")
        except Exception as e:
            print(f"Error sharing spreadsheet: {e}")


# Command-line interface
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Export prospects to Google Sheets')
    parser.add_argument('--name', type=str, help='Spreadsheet name')
    parser.add_argument('--platform', type=str, default='all', help='Platform filter (instagram, twitter, all)')
    parser.add_argument('--min-score', type=int, default=0, help='Minimum priority score')
    parser.add_argument('--share', type=str, help='Email address to share with')
    parser.add_argument('--credentials', type=str, default='google_credentials.json', help='Path to credentials file')

    args = parser.parse_args()

    exporter = GoogleSheetsExporter(credentials_file=args.credentials)

    spreadsheet_url = exporter.export_prospects(
        spreadsheet_name=args.name,
        platform=args.platform,
        min_score=args.min_score
    )

    if spreadsheet_url and args.share:
        exporter.share_with_email(args.name, args.share, role='writer')

    print("\n✓ Export complete!")
    if spreadsheet_url:
        print(f"\n📊 Open your spreadsheet here:\n{spreadsheet_url}")
