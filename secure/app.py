from flask import Flask, render_template, request, redirect, url_for, flash, session
from config import Config
from models import Patient, db, User, Appointment
from datetime import datetime, timedelta
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from sqlalchemy import func

app = Flask(__name__)
app.config.from_object(Config)

# ------------------------------------------------------------------------------------
# CORRECTION SÉCURITÉ : Configuration des Cookies de Session
# ------------------------------------------------------------------------------------
# 1. HTTPOnly : Empêche JavaScript (document.cookie) de lire le cookie.
#    C'est la défense principale contre le vol de session via XSS.
app.config['SESSION_COOKIE_HTTPONLY'] = True 

# 2. SameSite : Empêche le navigateur d'envoyer le cookie lors de requêtes cross-site.
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

# 3. Secure : Si vous utilisez HTTPS en production, mettez ceci à True.
app.config['SESSION_COOKIE_SECURE'] = False 
# ------------------------------------------------------------------------------------

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

# ---------------------- SECURITÉ GLOBALE (CSP) ----------------------
@app.after_request
def add_security_headers(response):
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        # AJOUT DE 'unsafe-inline' ICI pour autoriser onclick et les scripts de graphiques
        "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com https://fonts.googleapis.com; "
        "font-src 'self' https://cdnjs.cloudflare.com https://fonts.gstatic.com; "
        "img-src 'self' data:; "
        "object-src 'none'; "
    )
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    return response
# ---------------------- LOGIN MANAGER ----------------------

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ---------------------- HOME ----------------------

@app.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


# ---------------------- SIGNUP ----------------------

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        full_name = request.form.get("full_name")
        sex = request.form.get("sex")
        role = request.form.get("role")

        # Vérifier si username déjà utilisé
        if User.query.filter_by(username=username).first():
            flash("Ce nom d'utilisateur existe déjà.", "signup_error")
            return redirect(url_for("signup"))

        # Vérification mot de passe
        if password != confirm_password:
            flash("Les mots de passe ne correspondent pas.", "signup_error")
            return redirect(url_for("signup"))

        # Créer l'utilisateur
        user = User(
            username=username,
            password=password,
            full_name=full_name,
            sex=sex,
            role=role,
            is_admin=True if role == "administrateur" else False
        )

        db.session.add(user)
        db.session.commit()
        
        # Le message flash est sûr côté Python, mais c'est le template qui décide de l'afficher brut ou échappé.
        # Ici, on garde le flash standard.
        flash(f"Bienvenue {username} !", "signup_success")
        return redirect(url_for("login"))

    return render_template("signup.html")

# ---------------------- LOGIN ----------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username, password=password).first()
        if user:
            login_user(user)
            flash("Connexion réussie !", "login_success")
            return redirect(url_for("dashboard"))

        flash("Identifiants invalides.", "login_error")

    return render_template("login.html")

# ---------------------- LOGOUT ----------------------

@app.route("/logout")
def logout():
    session.clear()
    flash("Vous avez été déconnecté.", "logout_info")
    return redirect(url_for("index"))

# ---------------------- DASHBOARD ----------------------

@app.route("/dashboard")
@login_required
def dashboard():
    appts = Appointment.query.order_by(Appointment.created_at.desc()).limit(5).all()
    total_users = Patient.query.count()
    total_appts = Appointment.query.count()
    today_appts = Appointment.query.filter(
        db.func.date(Appointment.date) == datetime.utcnow().date()
    ).count()

    stats_labels = []
    stats_values = []
    for i in range(6, -1, -1):
        day = datetime.utcnow().date() - timedelta(days=i)
        count = Appointment.query.filter(
            db.func.date(Appointment.date) == day
        ).count()
        stats_labels.append(day.strftime("%d/%m"))
        stats_values.append(count)

    top_patients_data = (
        db.session.query(Patient.name, func.count(Appointment.id))
        .join(Appointment)
        .group_by(Patient.id)
        .order_by(func.count(Appointment.id).desc())
        .limit(5)
        .all()
    )

    top_patients_labels = [p[0] for p in top_patients_data]
    top_patients_values = [p[1] for p in top_patients_data]

    return render_template(
        "dashboard.html",
        appts=appts,
        total_users=total_users,
        total_appts=total_appts,
        today_appts=today_appts,
        stats_labels=stats_labels,
        stats_values=stats_values,
        top_patients_labels=top_patients_labels,
        top_patients_values=top_patients_values
    )

# ---------------------- CREATE APPOINTMENT ----------------------

@app.route("/appointments/create", methods=["GET", "POST"])
@login_required
def create_appointment():
    patients = Patient.query.all()
    if request.method == "POST":
        patient_id = request.form.get("patient_id", "")
        date_str = request.form.get("date", "")
        note = request.form.get("note", "")

        try:
            date = datetime.fromisoformat(date_str)
        except:
            date = datetime.utcnow()

        appt = Appointment(
            patient_id=patient_id,
            date=date,
            note=note
        )
        db.session.add(appt)
        db.session.commit()
        flash("Rendez-vous créé.", "appointment_success")
        return redirect(url_for("view_appointments"))

    return render_template("create_appointment.html", patients=patients)

# ---------------------- VIEW ALL APPOINTMENTS ----------------------

@app.route("/appointments")
@login_required
def view_appointments():
    appts = Appointment.query.order_by(Appointment.created_at.desc()).all()
    patients = Patient.query.all()
    return render_template("view_appointments.html", appts=appts, patients=patients)

# ---------------------- EDIT APPOINTMENT ----------------------

@app.route("/appointments/<int:id>/edit", methods=["POST"])
@login_required
def edit_appointment(id):
    appt = Appointment.query.get(id)
    if not appt:
        flash("Rendez-vous introuvable.", "appointment_error")
        return redirect(url_for("view_appointments"))

    patient_id = request.form.get("patient_id")
    date_str = request.form.get("date", "")
    note = request.form.get("note", "")

    if patient_id:
        appt.patient_id = patient_id

    try:
        appt.date = datetime.fromisoformat(date_str)
    except:
        pass

    appt.note = note
    db.session.commit()
    flash("Rendez-vous modifié.", "appointment_success")
    return redirect(url_for("view_appointments"))

# ---------------------- DELETE APPOINTMENT ----------------------

@app.route("/appointments/<int:id>/delete")
@login_required
def delete_appointment(id):
    appt = Appointment.query.get(id)
    if appt:
        db.session.delete(appt)
        db.session.commit()
        flash("Rendez-vous supprimé.", "appointment_success")
    else:
        flash("Rendez-vous introuvable.", "appointment_error")
    return redirect(url_for("view_appointments"))

# ---------------------- VIEW ALL PATIENTS ----------------------

@app.route("/patients")
@login_required
def view_patients():
    patients = Patient.query.order_by(Patient.id.desc()).all()
    return render_template("view_patients.html", patients=patients)

# ---------------------- CREATE PATIENT ----------------------

@app.route("/patients/create", methods=["POST"])
@login_required
def create_patient():
    name = request.form.get("name", "")
    email = request.form.get("email", "")
    phone = request.form.get("phone", "")

    if not name:
        flash("Le nom du patient est obligatoire.", "patient_error")
        return redirect(url_for("view_patients"))

    new_p = Patient(name=name, email=email, phone=phone)
    db.session.add(new_p)
    db.session.commit()
    flash("Patient ajouté avec succès.", "patient_success")
    return redirect(url_for("view_patients"))

# ---------------------- EDIT PATIENT ----------------------

@app.route("/patients/<int:id>/edit", methods=["POST"])
@login_required
def edit_patient(id):
    p = Patient.query.get(id)
    if not p:
        flash("Patient introuvable.", "patient_error")
        return redirect(url_for("view_patients"))

    p.name = request.form.get("name", p.name)
    p.email = request.form.get("email", p.email)
    p.phone = request.form.get("phone", p.phone)

    db.session.commit()
    flash("Patient modifié.", "patient_success")
    return redirect(url_for("view_patients"))

# ---------------------- DELETE PATIENT ----------------------

@app.route("/patients/<int:id>/delete")
@login_required
def delete_patient(id):
    p = Patient.query.get(id)
    if not p:
        flash("Patient introuvable.", "patient_error")
        return redirect(url_for("view_patients"))

    if p.appointments:
        flash("Impossible de supprimer ce patient : il possède des rendez-vous.", "patient_warning")
        return redirect(url_for("view_patients"))

    db.session.delete(p)
    db.session.commit()
    flash("Patient supprimé.", "patient_success")
    return redirect(url_for("view_patients"))

# ---------------------- SEARCH ----------------------

@app.route("/search")
def search():
    q = request.args.get("q", "")
    results = (
        Appointment.query
        .join(Patient)
        .filter(Patient.name.contains(q))
        .all()
    )
    return render_template("search.html", q=q, results=results)

# ---------------------- SECURE SEARCH (ORM) ----------------------
# J'ai supprimé la route 'rawsearch' vulnérable à l'injection SQL
# car une application sécurisée ne devrait pas contenir de code vulnérable.

# ---------------------- DOM XSS DEMO ----------------------

@app.route("/vulnerable_dom")
def vulnerable_dom():
    return render_template("vulnerable_dom.html")

# ---------------------- DATETIME FILTER ----------------------

@app.template_filter('datetime_local')
def datetime_local(dt):
    if dt is None:
        return ""
    return dt.strftime("%Y-%m-%dT%H:%M")

@app.route("/test_dom")
def test_dom():
    return render_template("test_dom.html")


# ---------------------- MAIN ----------------------

if __name__ == "__main__":
    app.run(debug=True , port=5001)


