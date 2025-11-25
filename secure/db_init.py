from app import app
from models import db, User
with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        u = User(username='admin', password='admin', is_admin=True)
        db.session.add(u)
        db.session.commit()
        print("Utilisateur admin créé: admin / admin")
    else:
        print("Utilisateur admin déjà présent")
