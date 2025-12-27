import datetime
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, ForeignKey, Float
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

# Используем SQLite для простоты запуска (создаст файл arm_coach.db)
DATABASE_URL = "sqlite:///./arm_coach.db"

Base = declarative_base()
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True) # Telegram ID
    username = Column(String, nullable=True)
    full_name = Column(String)
    is_trainer = Column(Boolean, default=False)
    role = Column(String, default="student") # student, trainer
    category = Column(String, default="adult") # adult, junior
    weight = Column(Float, default=0.0)
    rating_elo = Column(Integer, default=1000) # King of Table rating
    balance = Column(Integer, default=0)
    
    # Связи
    weights = relationship("WeightLog", back_populates="user")
    subscriptions = relationship("Subscription", back_populates="user")

class WeightLog(Base):
    __tablename__ = "weight_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    weight = Column(Float)
    date = Column(DateTime, default=datetime.datetime.utcnow)
    
    user = relationship("User", back_populates="weights")

class Subscription(Base):
    __tablename__ = "subscriptions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    sessions_total = Column(Integer) # 8 или 12
    sessions_left = Column(Integer)
    purchase_date = Column(DateTime, default=datetime.datetime.utcnow)
    expiry_date = Column(DateTime)
    is_active = Column(Boolean, default=True)

    user = relationship("User", back_populates="subscriptions")

# Создаем таблицы
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()