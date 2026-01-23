// Dashboard JavaScript

let allProspects = [];

// Initialize dashboard on load
document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    loadProspects();

    // Set up filter event listeners
    document.getElementById('filter-platform').addEventListener('change', loadProspects);
    document.getElementById('filter-category').addEventListener('change', loadProspects);
    document.getElementById('filter-score').addEventListener('change', loadProspects);
    document.getElementById('filter-status').addEventListener('change', loadProspects);
    document.getElementById('sort-by').addEventListener('change', loadProspects);

    // Export buttons
    document.getElementById('export-btn').addEventListener('click', exportProspects);
    document.getElementById('google-sheets-btn').addEventListener('click', exportToGoogleSheets);

    // Check Google Sheets availability
    checkGoogleSheetsStatus();
});

// Load statistics
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const stats = await response.json();

        document.getElementById('total-prospects').textContent = stats.total_prospects;
        document.getElementById('high-priority').textContent = stats.high_priority;
        document.getElementById('contacted').textContent = stats.contacted;
        document.getElementById('qualified').textContent = stats.qualified;
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Load prospects with filters
async function loadProspects() {
    const container = document.getElementById('prospects-container');
    container.innerHTML = '<div class="loading">Loading prospects...</div>';

    const platform = document.getElementById('filter-platform').value;
    const category = document.getElementById('filter-category').value;
    const minScore = document.getElementById('filter-score').value;
    const status = document.getElementById('filter-status').value;
    const sortBy = document.getElementById('sort-by').value;

    const params = new URLSearchParams({
        platform,
        category,
        min_score: minScore,
        status,
        sort_by: sortBy,
        order: 'desc'
    });

    try {
        const response = await fetch(`/api/prospects?${params}`);
        allProspects = await response.json();

        if (allProspects.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">🔍</div>
                    <div class="empty-state-text">No prospects found</div>
                    <div class="empty-state-subtext">Try adjusting your filters or run a new search</div>
                </div>
            `;
            return;
        }

        renderProspects(allProspects);
    } catch (error) {
        console.error('Error loading prospects:', error);
        container.innerHTML = '<div class="loading">Error loading prospects</div>';
    }
}

// Render prospects to DOM
function renderProspects(prospects) {
    const container = document.getElementById('prospects-container');
    container.innerHTML = '';

    prospects.forEach(prospect => {
        const card = createProspectCard(prospect);
        container.appendChild(card);
    });
}

// Create prospect card element
function createProspectCard(prospect) {
    const card = document.createElement('div');
    card.className = `prospect-card ${prospect.priority_score >= 100 ? 'high-priority' : ''}`;

    const priorityFollows = prospect.follows_priority_accounts || [];
    const hasPriorityFollows = priorityFollows.length > 0;

    card.innerHTML = `
        <div class="priority-badge">Score: ${prospect.priority_score}</div>

        <div class="prospect-header">
            <img src="${prospect.profile_picture_url || 'https://via.placeholder.com/60'}"
                 alt="${prospect.username}"
                 class="prospect-avatar"
                 onerror="this.src='https://via.placeholder.com/60'">
            <div class="prospect-info">
                <div class="prospect-name">${prospect.full_name || prospect.username}</div>
                <div class="prospect-username">@${prospect.username}</div>
                <span class="prospect-platform">${prospect.platform}</span>
            </div>
        </div>

        ${prospect.bio ? `<div class="prospect-bio">${prospect.bio}</div>` : ''}

        <div class="prospect-metrics">
            <div class="metric">
                <div class="metric-value">${formatNumber(prospect.follower_count)}</div>
                <div class="metric-label">Followers</div>
            </div>
            <div class="metric">
                <div class="metric-value">${prospect.posts_per_week}</div>
                <div class="metric-label">Posts/Week</div>
            </div>
            <div class="metric">
                <div class="metric-value">${prospect.engagement_rate}%</div>
                <div class="metric-label">Engagement</div>
            </div>
            <div class="metric">
                <div class="metric-value">${getCategoryEmoji(prospect.category)}</div>
                <div class="metric-label">${formatCategory(prospect.category)}</div>
            </div>
        </div>

        <div class="prospect-tags">
            <span class="tag tag-category">${formatCategory(prospect.category)}</span>
            ${prospect.is_verified ? '<span class="tag tag-verified">✓ Verified</span>' : ''}
            ${prospect.priority_score >= 100 ? '<span class="tag tag-priority">⭐ High Priority</span>' : ''}
        </div>

        ${hasPriorityFollows ? `
            <div class="priority-follows">
                <div class="priority-follows-label">🎯 Follows Priority Accounts:</div>
                <div class="priority-follows-list">${priorityFollows.join(', ')}</div>
            </div>
        ` : ''}

        <div class="prospect-actions">
            <a href="${prospect.profile_url}" target="_blank" class="btn-view">
                View Profile
            </a>
            <button class="btn-status" onclick="updateProspectStatus(${prospect.id}, '${prospect.status}')">
                ${getStatusLabel(prospect.status)}
            </button>
        </div>
    `;

    return card;
}

// Format large numbers
function formatNumber(num) {
    if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'K';
    }
    return num;
}

// Get category emoji
function getCategoryEmoji(category) {
    const emojis = {
        'influencer': '📱',
        'information_product_coach': '🎓',
        'ecom_or_brand_owner': '🛍️'
    };
    return emojis[category] || '👤';
}

// Format category name
function formatCategory(category) {
    const names = {
        'influencer': 'Influencer',
        'information_product_coach': 'Coach',
        'ecom_or_brand_owner': 'Ecom/Brand'
    };
    return names[category] || category;
}

// Get status label
function getStatusLabel(status) {
    const labels = {
        'new': 'Mark as Contacted',
        'contacted': 'Mark as Interested',
        'interested': 'Mark as Qualified',
        'qualified': 'Qualified ✓',
        'not_interested': 'Not Interested'
    };
    return labels[status] || 'Update Status';
}

// Update prospect status
async function updateProspectStatus(prospectId, currentStatus) {
    const statusFlow = ['new', 'contacted', 'interested', 'qualified'];
    const currentIndex = statusFlow.indexOf(currentStatus);
    const newStatus = statusFlow[Math.min(currentIndex + 1, statusFlow.length - 1)];

    try {
        const response = await fetch(`/api/prospects/${prospectId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                status: newStatus,
                contacted: newStatus !== 'new'
            })
        });

        if (response.ok) {
            await loadStats();
            await loadProspects();
        }
    } catch (error) {
        console.error('Error updating prospect status:', error);
    }
}

// Export prospects to Excel
function exportProspects() {
    const platform = document.getElementById('filter-platform').value;
    const minScore = document.getElementById('filter-score').value;

    const params = new URLSearchParams({
        platform,
        min_score: minScore
    });

    window.location.href = `/api/export?${params}`;
}

// Check if Google Sheets is available
async function checkGoogleSheetsStatus() {
    try {
        const response = await fetch('/api/google-sheets-status');
        const status = await response.json();

        const btn = document.getElementById('google-sheets-btn');

        if (!status.available) {
            btn.disabled = true;
            btn.title = 'Google Sheets not configured. See setup guide.';
            if (!status.credentials_exists) {
                btn.textContent = '📗 Google Sheets (Setup Required)';
            }
        }
    } catch (error) {
        console.error('Error checking Google Sheets status:', error);
    }
}

// Export prospects to Google Sheets
async function exportToGoogleSheets() {
    const btn = document.getElementById('google-sheets-btn');
    const originalText = btn.textContent;

    btn.disabled = true;
    btn.textContent = '⏳ Exporting...';

    const platform = document.getElementById('filter-platform').value;
    const minScore = document.getElementById('filter-score').value;

    const params = new URLSearchParams({
        platform,
        min_score: minScore
    });

    try {
        const response = await fetch(`/api/export-google-sheets?${params}`);
        const result = await response.json();

        if (result.success) {
            btn.textContent = '✅ Exported!';

            // Show success message with link
            alert(`✅ Successfully exported to Google Sheets!\n\nClick OK to open the spreadsheet.`);

            // Open the spreadsheet in a new tab
            window.open(result.url, '_blank');

            // Reset button after 3 seconds
            setTimeout(() => {
                btn.textContent = originalText;
                btn.disabled = false;
            }, 3000);
        } else {
            alert(`❌ Export failed: ${result.message || 'Unknown error'}`);
            btn.textContent = originalText;
            btn.disabled = false;
        }
    } catch (error) {
        console.error('Error exporting to Google Sheets:', error);
        alert('❌ Export failed. Check console for details.');
        btn.textContent = originalText;
        btn.disabled = false;
    }
}
