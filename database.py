"""
قاعدة البيانات والنماذج
Database models for the smart driver bot
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

# إنشاء قاعدة البيانات
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./smart_driver.db")
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    """نموذج المستخدم (السائق)"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(String, unique=True, index=True)
    username = Column(String, nullable=True)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # العلاقات
    tasks = relationship("Task", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")


class Group(Base):
    """نموذج القروب"""
    __tablename__ = "groups"
    
    id = Column(Integer, primary_key=True, index=True)
    group_id = Column(String, unique=True, index=True)
    group_name = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_monitored = Column(Boolean, default=True)
    
    # العلاقات
    messages = relationship("Message", back_populates="group", cascade="all, delete-orphan")


class Task(Base):
    """نموذج المهمة (الطلب الذكي)"""
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    task_description = Column(Text)  # الوصف الأصلي من المستخدم
    
    # المعلومات المستخرجة
    origin = Column(String, nullable=True)  # نقطة الانطلاق
    destination = Column(String, nullable=True)  # الوجهة
    task_type = Column(String, nullable=True)  # نوع المهمة (مراقبة منطقة، مراقبة وجهة، إلخ)
    
    # الوقت والحالة
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)  # متى تنتهي المهمة
    is_active = Column(Boolean, default=True)
    
    # العلاقات
    user = relationship("User", back_populates="tasks")
    matches = relationship("Match", back_populates="task", cascade="all, delete-orphan")


class Message(Base):
    """نموذج الرسالة المحللة"""
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    group_id = Column(Integer, ForeignKey("groups.id"), index=True)
    message_id = Column(String)  # معرف الرسالة في تليجرام
    sender_id = Column(String, nullable=True)  # معرف المرسل
    sender_name = Column(String, nullable=True)
    text = Column(Text)  # نص الرسالة الأصلي
    
    # المعلومات المستخرجة
    origin = Column(String, nullable=True)
    destination = Column(String, nullable=True)
    message_type = Column(String, nullable=True)  # نوع الرسالة (طلب مشوار، إلخ)
    confidence_score = Column(Float, default=0.0)  # درجة الثقة (0-1)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # العلاقات
    group = relationship("Group", back_populates="messages")
    matches = relationship("Match", back_populates="message", cascade="all, delete-orphan")


class Match(Base):
    """نموذج المطابقة (عندما تطابق رسالة مع مهمة)"""
    __tablename__ = "matches"
    
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), index=True)
    message_id = Column(Integer, ForeignKey("messages.id"), index=True)
    
    # درجة التطابق
    match_score = Column(Float)  # 0-1
    match_reason = Column(Text)  # السبب
    
    created_at = Column(DateTime, default=datetime.utcnow)
    notification_sent = Column(Boolean, default=False)
    
    # العلاقات
    task = relationship("Task", back_populates="matches")
    message = relationship("Message", back_populates="matches")


class Notification(Base):
    """نموذج التنبيه"""
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=True)
    
    title = Column(String)
    content = Column(Text)
    message_link = Column(String, nullable=True)  # رابط الرسالة
    
    created_at = Column(DateTime, default=datetime.utcnow)
    is_read = Column(Boolean, default=False)
    sent_to_telegram = Column(Boolean, default=False)
    
    # العلاقات
    user = relationship("User", back_populates="notifications")


# إنشاء جميع الجداول
def init_db():
    """إنشاء قاعدة البيانات والجداول"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """الحصول على جلسة قاعدة البيانات"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
