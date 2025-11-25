# RdvMed - VERSION VULNÉRABLE (Flask + MySQL) — Démo XSS

## But
Projet pédagogique pour démontrer les vulnérabilités Cross-Site Scripting (reflected, stored, DOM) et leur correction.  
Cette version est **intentionnellement vulnérable** — à n'exécuter que dans un environnement local contrôlé.

## Structure
vulnerable/
├─ app.py
├─ config.py
├─ models.py
├─ forms.py
├─ init_db.py
├─ run_listener.py
├─ requirements.txt
├─ templates/
└─ static/
## Prérequis
- Python 3.8+
- MySQL (ou MariaDB) avec phpMyAdmin optionnel
- (Optionnel) OWASP ZAP pour scanner

## Installation (rapide)
1. Crée un virtualenv et active-le :
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
2. Crée la base MySQL (via phpMyAdmin ou CLI) — voir la section plus bas.

3. Configure .env ou config.py:
DATABASE_URL=mysql+pymysql://rdvuser:rdvpass@127.0.0.1:3306/rdvdb

4. Initialise la base :
python init_db.py

5. Lance l'application :
python app.py
# ou
flask run
Site : http://127.0.0.1:5000

6. Lance le listener pour capter exfiltration (optionnel) :
python run_listener.py
# écoute sur http://127.0.0.1:9000/collect