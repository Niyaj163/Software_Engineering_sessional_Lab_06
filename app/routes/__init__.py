from app.routes.main_routes import main_bp
from app.routes.auth_routes import auth_bp
from app.routes.issue_routes import issue_bp
from app.routes.admin_routes import admin_bp
from app.routes.staff_routes import staff_bp
from app.routes.api_routes import api_bp

__all__ = ['main_bp', 'auth_bp', 'issue_bp', 'admin_bp', 'staff_bp', 'api_bp']
