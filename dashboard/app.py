import sys
import os
from flask import Flask, render_template, jsonify, request, send_file
from datetime import datetime
import pandas as pd
from io import BytesIO

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prospect_finder.database.models import Prospect, SearchLog, get_session

try:
    from prospect_finder.export.google_sheets_exporter import GoogleSheetsExporter
    GOOGLE_SHEETS_AVAILABLE = True
except ImportError:
    GOOGLE_SHEETS_AVAILABLE = False
    print("Note: Google Sheets export not available. Install dependencies and add credentials.")

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/prospects')
def get_prospects():
    """Get all prospects with optional filtering"""
    session = get_session()

    # Get query parameters for filtering
    platform = request.args.get('platform', 'all')
    category = request.args.get('category', 'all')
    min_score = request.args.get('min_score', 0, type=int)
    status = request.args.get('status', 'all')
    sort_by = request.args.get('sort_by', 'priority_score')
    order = request.args.get('order', 'desc')

    # Build query
    query = session.query(Prospect)

    if platform != 'all':
        query = query.filter(Prospect.platform == platform)

    if category != 'all':
        query = query.filter(Prospect.category == category)

    if min_score > 0:
        query = query.filter(Prospect.priority_score >= min_score)

    if status != 'all':
        query = query.filter(Prospect.status == status)

    # Apply sorting
    if order == 'desc':
        query = query.order_by(getattr(Prospect, sort_by).desc())
    else:
        query = query.order_by(getattr(Prospect, sort_by).asc())

    prospects = query.all()

    # Convert to dict
    result = []
    for p in prospects:
        result.append({
            'id': p.id,
            'username': p.username,
            'platform': p.platform,
            'full_name': p.full_name,
            'bio': p.bio,
            'follower_count': p.follower_count,
            'posts_per_week': p.posts_per_week,
            'engagement_rate': p.engagement_rate,
            'category': p.category,
            'is_verified': p.is_verified,
            'follows_priority_accounts': p.follows_priority_accounts or [],
            'priority_score': p.priority_score,
            'profile_url': p.profile_url,
            'profile_picture_url': p.profile_picture_url,
            'status': p.status,
            'contacted': p.contacted,
            'discovered_date': p.discovered_date.isoformat() if p.discovered_date else None
        })

    session.close()
    return jsonify(result)

@app.route('/api/prospects/<int:prospect_id>', methods=['PUT'])
def update_prospect(prospect_id):
    """Update prospect status or notes"""
    session = get_session()
    prospect = session.query(Prospect).get(prospect_id)

    if not prospect:
        return jsonify({'error': 'Prospect not found'}), 404

    data = request.json

    if 'status' in data:
        prospect.status = data['status']

    if 'contacted' in data:
        prospect.contacted = data['contacted']
        if data['contacted']:
            prospect.contacted_date = datetime.utcnow()

    if 'notes' in data:
        prospect.notes = data['notes']

    prospect.last_updated = datetime.utcnow()
    session.commit()
    session.close()

    return jsonify({'success': True})

@app.route('/api/stats')
def get_stats():
    """Get dashboard statistics"""
    session = get_session()

    total_prospects = session.query(Prospect).count()
    high_priority = session.query(Prospect).filter(Prospect.priority_score >= 100).count()
    contacted = session.query(Prospect).filter(Prospect.contacted == True).count()
    qualified = session.query(Prospect).filter(Prospect.status == 'qualified').count()

    # Prospects by platform
    platforms = session.query(
        Prospect.platform,
        Prospect.__table__.c.platform
    ).group_by(Prospect.platform).all()

    platform_counts = {}
    for platform, _ in platforms:
        count = session.query(Prospect).filter(Prospect.platform == platform).count()
        platform_counts[platform] = count

    # Prospects by category
    categories = session.query(
        Prospect.category,
        Prospect.__table__.c.category
    ).group_by(Prospect.category).all()

    category_counts = {}
    for category, _ in categories:
        count = session.query(Prospect).filter(Prospect.category == category).count()
        category_counts[category] = count

    # Recent searches
    recent_searches = session.query(SearchLog).order_by(
        SearchLog.search_date.desc()
    ).limit(5).all()

    search_logs = []
    for log in recent_searches:
        search_logs.append({
            'platform': log.platform,
            'query': log.search_query,
            'results': log.results_found,
            'date': log.search_date.isoformat()
        })

    session.close()

    return jsonify({
        'total_prospects': total_prospects,
        'high_priority': high_priority,
        'contacted': contacted,
        'qualified': qualified,
        'by_platform': platform_counts,
        'by_category': category_counts,
        'recent_searches': search_logs
    })

@app.route('/api/export')
def export_prospects():
    """Export prospects to Excel"""
    session = get_session()

    # Get filter parameters
    platform = request.args.get('platform', 'all')
    min_score = request.args.get('min_score', 0, type=int)

    # Build query
    query = session.query(Prospect)

    if platform != 'all':
        query = query.filter(Prospect.platform == platform)

    if min_score > 0:
        query = query.filter(Prospect.priority_score >= min_score)

    query = query.order_by(Prospect.priority_score.desc())
    prospects = query.all()

    # Create DataFrame
    data = []
    for p in prospects:
        data.append({
            'Username': p.username,
            'Platform': p.platform,
            'Full Name': p.full_name,
            'Followers': p.follower_count,
            'Posts/Week': p.posts_per_week,
            'Engagement Rate': f"{p.engagement_rate}%",
            'Category': p.category,
            'Priority Score': p.priority_score,
            'Follows Priority Accounts': ', '.join(p.follows_priority_accounts or []),
            'Verified': 'Yes' if p.is_verified else 'No',
            'Profile URL': p.profile_url,
            'Email': p.email or '',
            'Website': p.website or '',
            'Bio': p.bio or '',
            'Status': p.status,
            'Contacted': 'Yes' if p.contacted else 'No',
            'Notes': p.notes or ''
        })

    df = pd.DataFrame(data)

    # Create Excel file in memory
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Prospects')

    output.seek(0)
    session.close()

    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'prospects_{datetime.now().strftime("%Y%m%d")}.xlsx'
    )

@app.route('/api/export-google-sheets')
def export_to_google_sheets():
    """Export prospects to Google Sheets"""
    if not GOOGLE_SHEETS_AVAILABLE:
        return jsonify({
            'error': 'Google Sheets integration not available',
            'message': 'Install dependencies and set up credentials'
        }), 500

    try:
        # Get filter parameters
        platform = request.args.get('platform', 'all')
        min_score = request.args.get('min_score', 0, type=int)

        # Create exporter
        exporter = GoogleSheetsExporter()

        # Generate spreadsheet name
        spreadsheet_name = f"Podcast Prospects - {datetime.now().strftime('%Y-%m-%d %H:%M')}"

        # Export
        spreadsheet_url = exporter.export_prospects(
            spreadsheet_name=spreadsheet_name,
            platform=platform,
            min_score=min_score
        )

        if spreadsheet_url:
            return jsonify({
                'success': True,
                'url': spreadsheet_url,
                'message': 'Prospects exported to Google Sheets successfully'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'No prospects found matching criteria'
            }), 404

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'message': 'Failed to export to Google Sheets. Check your credentials.'
        }), 500

@app.route('/api/google-sheets-status')
def google_sheets_status():
    """Check if Google Sheets integration is available"""
    credentials_exists = os.path.exists('google_credentials.json')
    return jsonify({
        'available': GOOGLE_SHEETS_AVAILABLE and credentials_exists,
        'credentials_exists': credentials_exists
    })

if __name__ == '__main__':
    print("\n" + "="*60)
    print("Podcast Prospect Finder Dashboard")
    print("="*60)
    print("\nDashboard running at: http://localhost:5000")
    print("\nPress Ctrl+C to stop\n")

    app.run(debug=True, host='0.0.0.0', port=5000)
