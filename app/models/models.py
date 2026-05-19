from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Float, Enum, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.base import Base

class SubscriptionStatus(enum.Enum):
    TRIAL = "trial"
    ACTIVE = "active"
    EXPIRED = "expired"
    CANCELED = "canceled"

class UserLevel(enum.Enum):
    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"
    C2 = "C2"

class Tutor(Base):
    __tablename__ = 'tutors'

    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, unique=True, index=True, nullable=False)
    username = Column(String, nullable=True)
    registered_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # B2B2C: Tutor has many students (users)
    students = relationship("User", back_populates="tutor")
    subscription = relationship("Subscription", back_populates="tutor", uselist=False)

class Subscription(Base):
    __tablename__ = 'subscriptions'

    id = Column(Integer, primary_key=True, index=True)
    tutor_id = Column(Integer, ForeignKey('tutors.id'), unique=True)
    status = Column(Enum(SubscriptionStatus), default=SubscriptionStatus.TRIAL)
    trial_students_limit = Column(Integer, default=3)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    
    tutor = relationship("Tutor", back_populates="subscription")

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, unique=True, index=True, nullable=False)
    username = Column(String, nullable=True)
    tutor_id = Column(Integer, ForeignKey('tutors.id'))
    level = Column(Enum(UserLevel), default=UserLevel.A1)
    registered_at = Column(DateTime(timezone=True), server_default=func.now())
    
    tutor = relationship("Tutor", back_populates="students")
    progress = relationship("Progress", back_populates="user")

class Quest(Base):
    __tablename__ = 'quests'

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    universe = Column(String, nullable=False) # e.g., "Harry Potter"
    category = Column(String, nullable=False) # e.g., "Kids", "Teens", "Adults"
    level = Column(Enum(UserLevel), nullable=False)
    track = Column(String, nullable=False) # "Vocabulary", "Grammar", "Reading", "Writing"
    content = Column(Text, nullable=False)
    
    progress_records = relationship("Progress", back_populates="quest")

class Progress(Base):
    __tablename__ = 'progress'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    quest_id = Column(Integer, ForeignKey('quests.id'))
    status = Column(String, default="started") # e.g., started, pending_review, completed
    score = Column(Float, nullable=True)
    ai_feedback = Column(Text, nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    user = relationship("User", back_populates="progress")
    quest = relationship("Quest", back_populates="progress_records")
