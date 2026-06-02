from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from pydantic import BaseModel, validator
import secrets

from ...core.database import get_db
from ...models.user import User

router = APIRouter(prefix="/auth", tags=["Авторизация"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")

# Хранилище токенов: ключ - токен, значение - email пользователя
token_storage = {}


class UserCreate(BaseModel):
    email: str
    full_name: str
    password: str

    @validator('email')
    def email_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Email не может быть пустым')
        return v.strip()

    @validator('password')
    def password_strength(cls, v):
        if len(v) < 6:
            raise ValueError('Пароль должен содержать не менее 6 символов')
        if len(v) > 50:
            raise ValueError('Пароль не должен превышать 50 символов')
        return v


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    is_active: bool
    created_at: str = None


class Token(BaseModel):
    access_token: str
    token_type: str


class UpdateProfileBody(BaseModel):
    full_name: str
    email: str


class ChangePasswordBody(BaseModel):
    old_password: str
    new_password: str


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password):
    return pwd_context.hash(password)


@router.post("/register", response_model=UserOut)
def register(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email уже зарегистрирован")

    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        full_name=user.full_name,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return {
        "id": db_user.id,
        "email": db_user.email,
        "full_name": db_user.full_name,
        "is_active": db_user.is_active,
        "created_at": db_user.created_at.isoformat() if db_user.created_at else None
    }


@router.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")

    access_token = secrets.token_urlsafe(32)
    token_storage[access_token] = user.email

    return {"access_token": access_token, "token_type": "bearer"}


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Не удалось подтвердить учетные данные",
    )

    user_email = token_storage.get(token)
    if not user_email:
        raise credentials_exception

    user = db.query(User).filter(User.email == user_email).first()
    if not user:
        raise credentials_exception

    return user


@router.post("/logout")
def logout(token: str = Depends(oauth2_scheme)):
    if token in token_storage:
        del token_storage[token]
    return {"success": True}


@router.get("/me", response_model=UserOut)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "is_active": current_user.is_active,
        "created_at": current_user.created_at.isoformat() if current_user.created_at else None
    }


@router.put("/update-profile")
def update_profile(data: UpdateProfileBody, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Обновляет профиль пользователя"""

    # Получаем текущего пользователя по токену
    user_email = token_storage.get(token)
    if not user_email:
        raise HTTPException(status_code=401, detail="Не авторизован")

    user = db.query(User).filter(User.email == user_email).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    # Проверяем, не занят ли новый email другим пользователем
    if data.email != user.email:
        existing = db.query(User).filter(User.email == data.email).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email уже зарегистрирован")

    # Обновляем данные
    user.full_name = data.full_name
    old_email = user.email
    user.email = data.email

    db.commit()
    db.refresh(user)

    # Обновляем токен в хранилище (если email изменился)
    if old_email != data.email:
        token_storage[token] = data.email

    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat() if user.created_at else None
    }


@router.put("/change-password")
def change_password(data: ChangePasswordBody, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Изменяет пароль пользователя"""

    # Получаем текущего пользователя по токену
    user_email = token_storage.get(token)
    if not user_email:
        raise HTTPException(status_code=401, detail="Не авторизован")

    user = db.query(User).filter(User.email == user_email).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    if not verify_password(data.old_password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Неверный текущий пароль")

    if len(data.new_password) < 6:
        raise HTTPException(status_code=400, detail="Новый пароль должен содержать не менее 6 символов")

    user.hashed_password = get_password_hash(data.new_password)
    db.commit()

    return {"success": True}