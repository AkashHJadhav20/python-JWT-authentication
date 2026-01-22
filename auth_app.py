from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from passlib.context import CryptContext
from jose import jwt, JWTError
from pydantic import BaseModel
import mysql.connector
from datetime import datetime, timedelta

# ---------------- CONFIG ----------------
SECRET_KEY = "VERY_SECRET_KEY_CHANGE_ME"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# ---------------- APP ----------------
app = FastAPI()
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ---------------- MYSQL CONNECTION ----------------
conn = mysql.connector.connect(
    host="localhost",
    user="root",          # replace with your MySQL username
    password="1q2w3e4r5t",  # replace with your MySQL password
    database="auth_db"
)
cursor = conn.cursor(dictionary=True)

# ---------------- Pydantic Models ----------------
class RegisterRequest(BaseModel):
    email: str
    password: str
    role: str = "user"

class LoginRequest(BaseModel):
    email: str
    password: str

# ---------------- UTILITY FUNCTIONS ----------------
def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(password, hashed):
    return pwd_context.verify(password, hashed)

def create_token(data: dict):
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    data.update({"exp": expire})
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

# ---------------- DEPENDENCIES ----------------
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    cursor.execute("SELECT * FROM token_blacklist WHERE token=%s", (token,))
    if cursor.fetchone():
        raise HTTPException(status_code=401, detail="Token has been logged out")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

def admin_only(user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    return user

# ---------------- ROUTES ----------------
@app.post("/register")
def register(data: RegisterRequest):
    hashed = hash_password(data.password)
    try:
        cursor.execute(
            "INSERT INTO users (email, password, role) VALUES (%s, %s, %s)",
            (data.email, hashed, data.role)
        )
        conn.commit()
        return {"message": "User registered successfully"}
    except mysql.connector.IntegrityError:
        raise HTTPException(status_code=400, detail="User already exists")

@app.post("/login")
def login(data: LoginRequest):
    cursor.execute("SELECT id, password, role FROM users WHERE email=%s", (data.email,))
    user = cursor.fetchone()
    if not user or not verify_password(data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_token({"user_id": user["id"], "role": user["role"]})
    return {"access_token": token}

@app.post("/logout")
def logout(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    cursor.execute("INSERT INTO token_blacklist (token) VALUES (%s)", (token,))
    conn.commit()
    return {"message": "Logged out successfully"}

@app.get("/me")
def me(user=Depends(get_current_user)):
    return user

@app.get("/admin/users")
def all_users(admin=Depends(admin_only)):
    cursor.execute("SELECT id, email, role FROM users")
    return cursor.fetchall()
