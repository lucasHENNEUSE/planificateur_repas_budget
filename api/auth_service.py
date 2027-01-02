"""
auth_service.py : la sécurité des comptes.
Ce fichier protège les mots de passe et gère les jetons.
Un jeton est comme un badge : il prouve que l'utilisateur s'est connecté.
"""
import os
import jwt
import bcrypt
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# La clé secrète sert à signer les jetons. Sans elle, l'application refuse de démarrer.
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY manquante : ajoute-la dans le fichier .env")

# La méthode utilisée pour signer les jetons
ALGORITHM = "HS256"

# Récupère le jeton envoyé avec chaque demande
security = HTTPBearer()


# ---------- Les mots de passe ----------

def get_password_hash(password: str) -> str:
    """Transforme le mot de passe en empreinte illisible, pour ne jamais l'enregistrer en clair."""
    # encode et decode : bcrypt travaille avec des octets, la base avec du texte
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Vérifie que le mot de passe tapé correspond à l'empreinte enregistrée."""
    return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())


# ---------- Les jetons ----------

def create_access_token(data: dict, expires_delta: timedelta = timedelta(hours=2)):
    """Crée un jeton valable 2 heures."""
    expiration = datetime.now(timezone.utc) + expires_delta
    # Le jeton contient les informations de l'utilisateur et sa date de fin
    return jwt.encode({**data, "exp": expiration}, SECRET_KEY, algorithm=ALGORITHM)


def verify_token(credentials: HTTPAuthorizationCredentials = Security(security)):
    """Vérifie le jeton. S'il est bon, retourne les informations de l'utilisateur."""
    try:
        return jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        # Le jeton a plus de 2 heures
        raise HTTPException(status_code=401, detail="Votre session a expiré. Veuillez vous reconnecter.")
    except jwt.InvalidTokenError:
        # Le jeton est faux ou a été modifié
        raise HTTPException(status_code=401, detail="Jeton de sécurité invalide.")
