from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
import bcrypt
import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from utils.limiter import limiter
from sqlalchemy.orm import Session
from db.database import get_db
from db import models
import os
from dotenv import load_dotenv
from pydantic import BaseModel

# Modelos Pydantic para requests
class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str

# Cargar variables de entorno
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise ValueError("Falta SECRET_KEY en el entorno. No se puede iniciar el bot de forma segura.")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 # 1 dia expira

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/login")

router = APIRouter()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception:
        return False

def get_password_hash(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire, "jti": uuid.uuid4().hex})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_admin_if_not_exists(db: Session):
    admin = db.query(models.User).filter(models.User.username == "admin").first()
    if not admin:
        default_pw = os.getenv("ADMIN_DEFAULT_PASSWORD", "admin123")
        hashed_pw = get_password_hash(default_pw)
        admin = models.User(username="admin", password_hash=hashed_pw, role=models.RoleEnum.admin, must_change_password=True)
        db.add(admin)
        db.commit()
        db.refresh(admin)

@router.post("/api/login")
@limiter.limit("5/minute")
def login_for_access_token(request: Request, form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role.value}, expires_delta=access_token_expires
    )
    
    # Audit log the login
    new_log = models.AuditLog(user_id=user.id, action="LOGIN", module="AUTH", severity="INFO")
    db.add(new_log)
    db.commit()
    
    return {
        "access_token": access_token, 
        "token_type": "bearer", 
        "role": user.role.value,
        "must_change_password": user.must_change_password
    }

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        jti: str = payload.get("jti")
        if username is None or jti is None:
            raise credentials_exception
            
        # Verificar si el token está revocado
        is_revoked = db.query(models.RevokedToken).filter(models.RevokedToken.jti == jti).first()
        if is_revoked:
            raise credentials_exception
            
    except JWTError:
        raise credentials_exception
    user = db.query(models.User).filter(models.User.username == username).first()
    if user is None:
        raise credentials_exception
    return user

def verify_operator_or_admin(current_user: models.User = Depends(get_current_user)):
    if current_user.role not in [models.RoleEnum.admin, models.RoleEnum.operator]:
        raise HTTPException(status_code=403, detail="Permisos tácticos insuficientes")
    return current_user

@router.get("/api/audit")
def get_audit_logs(
    user_id: Optional[int] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    current_user: models.User = Depends(verify_operator_or_admin), 
    db: Session = Depends(get_db)
):
    query = db.query(models.AuditLog)
    
    if user_id is not None:
        query = query.filter(models.AuditLog.user_id == user_id)
        
    if from_date:
        try:
            from_dt = datetime.strptime(from_date, "%Y-%m-%d")
            query = query.filter(models.AuditLog.timestamp >= from_dt)
        except ValueError:
            pass
            
    if to_date:
        try:
            to_dt = datetime.strptime(to_date, "%Y-%m-%d") + timedelta(days=1)
            query = query.filter(models.AuditLog.timestamp < to_dt)
        except ValueError:
            pass
            
    logs = query.order_by(models.AuditLog.timestamp.desc()).limit(50).all()
    
    # Enrich with usernames
    result = []
    for log in logs:
        log_dict = {
            "id": log.id,
            "action": log.action,
            "timestamp": log.timestamp,
            "module": log.module,
            "severity": log.severity,
            "username": log.user.username if log.user else "System"
        }
        result.append(log_dict)
    return result

@router.post("/api/logout")
def logout(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        jti: str = payload.get("jti")
        if jti:
            revoked_token = models.RevokedToken(jti=jti)
            db.add(revoked_token)
            db.commit()
    except JWTError:
        pass
    return {"message": "Logged out successfully"}

@router.post("/api/users/change_password")
@limiter.limit("5/minute")
def change_password(
    request: Request,
    payload: ChangePasswordRequest, 
    current_user: models.User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    if not verify_password(payload.old_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="Contraseña actual incorrecta")
        
    if len(payload.new_password) < 8:
        raise HTTPException(status_code=400, detail="La nueva contraseña debe tener al menos 8 caracteres")
        
    current_user.password_hash = get_password_hash(payload.new_password)
    current_user.must_change_password = False
    
    new_log = models.AuditLog(user_id=current_user.id, action="CHANGE_PASSWORD", module="AUTH", severity="INFO")
    db.add(new_log)
    db.commit()
    
    return {"message": "Contraseña actualizada exitosamente"}

@router.get("/api/users")
def get_users(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != models.RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Solo administradores")
    users = db.query(models.User).all()
    return [{"id": u.id, "username": u.username, "role": u.role.value} for u in users]

class UserCreate(BaseModel):
    username: str
    password: str
    role: str

@router.post("/api/users")
def create_user(data: UserCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != models.RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Solo administradores")
    if db.query(models.User).filter(models.User.username == data.username).first():
        raise HTTPException(status_code=400, detail="Usuario ya existe")
    
    hashed_pw = get_password_hash(data.password)
    enum_role = getattr(models.RoleEnum, data.role.lower(), models.RoleEnum.viewer)
    new_u = models.User(username=data.username, password_hash=hashed_pw, role=enum_role)
    db.add(new_u)
    
    new_log = models.AuditLog(user_id=current_user.id, action=f"CREAR_USUARIO_{data.username}", module="ADMIN", severity="CRITICAL")
    db.add(new_log)
    db.commit()
    return {"status": "created"}

@router.delete("/api/users/{user_id}")
def delete_user(user_id: int, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != models.RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Solo administradores")
    u = db.query(models.User).filter(models.User.id == user_id).first()
    if u and u.username != 'admin': # Proteger al superadmin
        db.delete(u)
        new_log = models.AuditLog(user_id=current_user.id, action=f"ELIMINAR_USUARIO_{u.username}", module="ADMIN", severity="CRITICAL")
        db.add(new_log)
        db.commit()
    return {"status": "deleted"}

class ActivityEvent(BaseModel):
    action: str
    module: str = "FRONTEND"
    severity: str = "INFO"

@router.post("/api/activity")
def log_user_activity(
    event: ActivityEvent,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Registra eventos de actividad del usuario generados por el frontend."""
    new_log = models.AuditLog(
        user_id=current_user.id,
        action=event.action[:200],
        module=event.module,
        severity=event.severity
    )
    db.add(new_log)
    db.commit()
    return {"status": "logged"}

@router.get("/api/sessions")
def get_active_sessions(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retorna la última actividad de cada usuario, simulando sesiones activas."""
    if current_user.role != models.RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Solo administradores")
    
    users = db.query(models.User).all()
    sessions = []
    for u in users:
        last_log = (
            db.query(models.AuditLog)
            .filter(models.AuditLog.user_id == u.id)
            .order_by(models.AuditLog.timestamp.desc())
            .first()
        )
        last_login = (
            db.query(models.AuditLog)
            .filter(models.AuditLog.user_id == u.id, models.AuditLog.action == "LOGIN")
            .order_by(models.AuditLog.timestamp.desc())
            .first()
        )
        sessions.append({
            "username": u.username,
            "role": u.role.value,
            "last_login": last_login.timestamp.strftime("%Y-%m-%d %H:%M:%S") if last_login else "Nunca",
            "last_activity": last_log.timestamp.strftime("%Y-%m-%d %H:%M:%S") if last_log else "Sin actividad",
            "last_action": last_log.action if last_log else "-",
            "status": "ACTIVO" if last_log and (datetime.utcnow() - last_log.timestamp).seconds < 300 else "INACTIVO"
        })
    return sessions
