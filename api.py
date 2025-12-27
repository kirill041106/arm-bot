from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import get_db, User, WeightLog, Subscription
from pydantic import BaseModel
import datetime

app = FastAPI()

# Разрешаем запросы с любого источника (для тестов)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Модели данных для приема JSON ---
class WeightInput(BaseModel):
    user_id: int
    weight: float

# --- ПРОГРАММА ТРЕНИРОВОК (Хардкод из твоего описания) ---
PROGRAM = {
    1: "Tuesday", # Вторник (в Python 0=Пн, 1=Вт)
    3: "Thursday", # Четверг
    5: "Saturday"  # Суббота
}

EXERCISES = {
    "Tuesday": [
        {"name": "Жим лежа", "sets": "5x8-12", "gif": "bench_press.gif"},
        {"name": "Отжимания на брусьях", "sets": "5x8-12", "gif": "dips.gif"},
        {"name": "Бок с поясом", "sets": "5x3-5", "gif": "side_pressure.gif"},
        {"name": "Центр захвата", "sets": "5x3-5", "gif": "center.gif"},
    ],
    "Thursday": [
        {"name": "Тяга верхнего блока", "sets": "5x8-12", "gif": "lat_pull.gif"},
        {"name": "Пронатор на скотте", "sets": "5x3-5", "gif": "pronator.gif"},
        {"name": "Угол на скотте", "sets": "5x3-5", "gif": "angle.gif"},
    ],
    "Saturday": [
        {"name": "Подъем по канату", "sets": "Max", "gif": "rope.gif"},
        {"name": "Тяга штанги к центру", "sets": "5x3-5", "gif": "barbell_row.gif"},
        {"name": "Бицепс стоя", "sets": "5x5-8", "gif": "bicep.gif"},
    ]
}

@app.get("/")
def read_root():
    return {"status": "ArmCoach API is running"}

@app.get("/user/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"error": "User not found"}
    
    # Светофор (когда была последняя тренировка) - заглушка
    last_seen = "Сегодня"
    status_color = "green"
    
    return {
        "full_name": user.full_name,
        "role": user.role,
        "rating": user.rating_elo,
        "balance": user.balance,
        "status": status_color
    }

@app.get("/schedule")
def get_schedule():
    today = datetime.datetime.today().weekday() # 0=Mon, 1=Tue...
    day_name = PROGRAM.get(today)
    
    if not day_name:
        return {"is_rest_day": True, "message": "Сегодня день отдыха! Восстанавливай связки."}
    
    return {
        "is_rest_day": False,
        "day_name": day_name,
        "exercises": EXERCISES[day_name]
    }

@app.post("/weight")
def log_weight(data: WeightInput, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == data.user_id).first()
    if user:
        user.weight = data.weight
        new_log = WeightLog(user_id=data.user_id, weight=data.weight)
        db.add(new_log)
        db.commit()
        return {"message": "Вес сохранен!", "current": user.weight}
    return {"error": "User error"}

@app.get("/leaderboard")
def get_leaderboard(db: Session = Depends(get_db)):
    # Топ по рейтингу King of Table
    users = db.query(User).order_by(User.rating_elo.desc()).limit(10).all()
    return [{"name": u.full_name, "rating": u.rating_elo} for u in users]