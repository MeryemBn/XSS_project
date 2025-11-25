import os
from dotenv import load_dotenv
load_dotenv()

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:@localhost/rdvdb"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # ----------------------------
    # VULNERABLE COOKIE SETTINGS
    # ----------------------------
    SESSION_COOKIE_HTTPONLY = False        # JS peut lire le cookie
    SESSION_COOKIE_SECURE = False          # Cookie accepté en HTTP
    SESSION_COOKIE_SAMESITE = None         # Autorise envoi cross-site
    REMEMBER_COOKIE_HTTPONLY = False       # Même principe pour remember-me
