import os
from dotenv import load_dotenv

load_dotenv()


class Config:
  SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
  DB_HOST = os.getenv("DB_HOST", "localhost")
  DB_USER = os.getenv("DB_USER", "root")
  DB_PASSWORD = os.getenv("DB_PASSWORD", "")
  DB_NAME = os.getenv("DB_NAME", "dm_boutique")

  UPLOAD_FOLDER = os.path.join("static", "uploads")
  ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
  MAX_CONTENT_LENGTH = 4 * 1024 * 1024  # 4 Mo max par image
  ADMIN_RECOVERY_KEY = os.getenv("ADMIN_RECOVERY_KEY", "dev-recovery-key")
  
  # Nom de la boutique (tu pourras le changer ici plus tard)
SHOP_NAME = os.getenv("SHOP_NAME", "DM Boutique🛍️")

# Sécurité des cookies de session
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_SECURE = False  # À passer à True quand le site sera en HTTPS

SEND_FILE_MAX_AGE_DEFAULT = 604800  # Cache navigateur de 7 jours pour /static