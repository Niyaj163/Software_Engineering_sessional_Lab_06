import os
from app import create_app
from app.extensions import db
from seed_data import seed_database

config_mode = os.environ.get('FLASK_CONFIG', 'development')
app = create_app(config_mode)

with app.app_context():
    db.create_all()
    # Auto-seed if database is clean
    from app.models.user import User
    if not User.query.filter_by(email='admin@fixtrack.edu').first():
        seed_database(app)

if __name__ == '__main__':
    print("Starting FixTrack – Smart Campus Issue & Maintenance Management System...")
    print("Accessible locally at: http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
