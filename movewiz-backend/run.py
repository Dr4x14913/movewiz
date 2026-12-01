from app import create_app
from app.db_upgrade import ensure_schema
from app.extensions import db

app = create_app()

with app.app_context():
    db.create_all()
    ensure_schema()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000, debug=True)
