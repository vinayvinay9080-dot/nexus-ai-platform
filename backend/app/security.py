import base64, hashlib, hmac, json, os, secrets, time
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session
from .config import settings
from .database import get_db
from .models import ApiKey, User

def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 240_000)
    return f"pbkdf2_sha256$240000${base64.b64encode(salt).decode()}${base64.b64encode(digest).decode()}"

def verify_password(password: str, stored: str) -> bool:
    try:
        _, rounds, salt, digest = stored.split("$", 3)
        candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), base64.b64decode(salt), int(rounds))
        return hmac.compare_digest(candidate, base64.b64decode(digest))
    except Exception:
        return False

def _b64(data: bytes) -> str: return base64.urlsafe_b64encode(data).rstrip(b"=").decode()
def _unb64(data: str) -> bytes: return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))

def create_token(user: User) -> str:
    header = _b64(json.dumps({"alg":"HS256","typ":"JWT"}).encode())
    payload = _b64(json.dumps({"sub":user.id,"email":user.email,"role":user.role,"exp":int(time.time())+settings.jwt_expire_minutes*60}).encode())
    signature = _b64(hmac.new(settings.jwt_secret.encode(), f"{header}.{payload}".encode(), hashlib.sha256).digest())
    return f"{header}.{payload}.{signature}"

def decode_token(token: str) -> dict:
    try:
        header, payload, signature = token.split(".")
        expected = _b64(hmac.new(settings.jwt_secret.encode(), f"{header}.{payload}".encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(signature, expected): raise ValueError("bad signature")
        data = json.loads(_unb64(payload))
        if data["exp"] < time.time(): raise ValueError("expired")
        return data
    except Exception as exc:
        raise HTTPException(401, "Invalid or expired token") from exc

def hash_api_key(key: str) -> str: return hashlib.sha256(key.encode()).hexdigest()
def new_api_key() -> str: return "nx_" + secrets.token_urlsafe(32)

def current_user(authorization: str | None = Header(default=None), x_api_key: str | None = Header(default=None), db: Session = Depends(get_db)) -> User:
    user = None
    if x_api_key:
        record = db.query(ApiKey).filter(ApiKey.key_hash == hash_api_key(x_api_key), ApiKey.is_active.is_(True)).first()
        if record: user = db.get(User, record.owner_id)
    elif authorization and authorization.lower().startswith("bearer "):
        user = db.get(User, decode_token(authorization[7:])["sub"])
    if not user or not user.is_active:
        raise HTTPException(401, "Authentication required")
    return user

def admin_user(user: User = Depends(current_user)) -> User:
    if user.role != "admin": raise HTTPException(403, "Admin access required")
    return user
