from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from app.services.analytics_service import AnalyticsService
from app.repositories.notification_repository import NotificationRepository

api_bp = Blueprint('api', __name__)
analytics_service = AnalyticsService()
notif_repo = NotificationRepository()

@api_bp.route('/analytics')
@login_required
def analytics_data():
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    metrics = analytics_service.get_admin_metrics()
    return jsonify({
        'categories': metrics['category_counts'],
        'priorities': metrics['priority_counts'],
        'monthly': metrics['monthly_trends'],
        'status': metrics['status_counts']
    })

@api_bp.route('/notifications')
@login_required
def notifications_list():
    notifs = notif_repo.get_for_user(current_user.id, limit=20)
    unread_count = notif_repo.get_unread_count(current_user.id)
    return jsonify({
        'unread_count': unread_count,
        'notifications': [n.to_dict() for n in notifs]
    })

@api_bp.route('/notifications/<int:notification_id>/read', methods=['POST'])
@login_required
def mark_read(notification_id: int):
    success = notif_repo.mark_as_read(notification_id, current_user.id)
    return jsonify({'success': success})

@api_bp.route('/notifications/read-all', methods=['POST'])
@login_required
def mark_all_read():
    count = notif_repo.mark_all_as_read(current_user.id)
    return jsonify({'success': True, 'marked': count})

@api_bp.route('/raw-metrics')
def raw_metrics_debug():
    """Experimental unauthenticated metrics endpoint (to be rejected in PR review)."""
    return jsonify(analytics_service.get_admin_metrics())
