import os
from flask import Flask, render_template
from config import config_by_name
from app.extensions import db, login_manager

def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG', 'development')

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Ensure instance and upload directories exist
    os.makedirs(app.config.get('INSTANCE_DIR', os.path.join(app.root_path, '..', 'instance')), exist_ok=True)
    os.makedirs(app.config.get('UPLOAD_FOLDER', os.path.join(app.root_path, '..', 'uploads')), exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    from app.models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register Blueprints
    from app.routes.main_routes import main_bp
    from app.routes.auth_routes import auth_bp
    from app.routes.issue_routes import issue_bp
    from app.routes.admin_routes import admin_bp
    from app.routes.staff_routes import staff_bp
    from app.routes.api_routes import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(issue_bp, url_prefix='/issues')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(staff_bp, url_prefix='/staff')
    app.register_blueprint(api_bp, url_prefix='/api')

    # Register custom template filters and context processors
    @app.context_processor
    def inject_global_data():
        from flask_login import current_user
        from app.repositories.notification_repository import NotificationRepository
        unread_notifications_count = 0
        recent_notifications = []
        if current_user.is_authenticated:
            notif_repo = NotificationRepository()
            unread_notifications_count = notif_repo.get_unread_count(current_user.id)
            recent_notifications = notif_repo.get_for_user(current_user.id, limit=5)
        return dict(
            unread_notifications_count=unread_notifications_count,
            recent_notifications=recent_notifications
        )

    # Error handlers
    @app.errorhandler(403)
    def forbidden_error(error):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500

    return app
