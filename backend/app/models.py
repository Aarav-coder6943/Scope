from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(String, primary_key=True, index=True)
    student_name = Column(String, default="Explorer")
    student_class = Column(Integer, nullable=True)
    location = Column(String, nullable=True)
    curriculum = Column(String, nullable=True)
    nickname = Column(String, nullable=True)
    xp = Column(Integer, default=0)
    streak = Column(Integer, default=0)
    last_active = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    textbook_scans = relationship("TextbookScan", back_populates="session")
    object_focus = relationship("ObjectFocus", back_populates="session")
    chat_messages = relationship("ChatMessage", back_populates="session")
    missions = relationship("Mission", back_populates="session")
    achievements = relationship("Achievement", back_populates="session")
    summaries = relationship("ClassSummary", back_populates="session")
    chapter_summaries = relationship("ChapterSummary", back_populates="session")
    psychometric_tests = relationship("PsychometricTest", back_populates="session")
    study_plans = relationship("StudyPlan", back_populates="session")
    profile_plans = relationship("ProfilePlan", back_populates="session")
    parent_reports = relationship("ParentReport", back_populates="session")


class TextbookScan(Base):
    __tablename__ = "textbook_scans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("user_sessions.id"))
    topic = Column(String)
    subtopics = Column(Text)
    concepts = Column(Text)
    keywords = Column(Text)
    difficulty = Column(String)
    raw_analysis = Column(Text)
    image_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("UserSession", back_populates="textbook_scans")


class ObjectFocus(Base):
    __tablename__ = "object_focus"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("user_sessions.id"))
    object_name = Column(String)
    concepts = Column(Text)
    explanations = Column(Text)
    real_world_examples = Column(Text)
    raw_analysis = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("UserSession", back_populates="object_focus")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("user_sessions.id"))
    role = Column(String)
    content = Column(Text)
    mode = Column(String, default="inquiry")
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("UserSession", back_populates="chat_messages")


class Mission(Base):
    __tablename__ = "missions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("user_sessions.id"))
    title = Column(String)
    description = Column(Text)
    concept = Column(String)
    status = Column(String, default="active")
    xp_reward = Column(Integer, default=50)
    evaluation = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    session = relationship("UserSession", back_populates="missions")


class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("user_sessions.id"))
    badge_name = Column(String)
    badge_icon = Column(String)
    description = Column(Text)
    earned_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("UserSession", back_populates="achievements")


class ClassSummary(Base):
    __tablename__ = "class_summaries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("user_sessions.id"))
    title = Column(String, default="Class Recording")
    summary = Column(Text)
    main_points = Column(Text)
    key_terms = Column(Text)
    revision_notes = Column(Text)
    quiz_questions = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("UserSession", back_populates="summaries")


class ChapterSummary(Base):
    __tablename__ = "chapter_summaries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("user_sessions.id"))
    chapter_title = Column(String)
    summary = Column(Text)
    key_concepts = Column(Text)
    definitions = Column(Text)
    formulas = Column(Text)
    exam_notes = Column(Text)
    likely_questions = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("UserSession", back_populates="chapter_summaries")


class GameProgress(Base):
    __tablename__ = "game_progress"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("user_sessions.id"))
    game_type = Column(String)
    score = Column(Integer, default=0)
    level = Column(Integer, default=1)
    data = Column(Text, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow)


class PsychometricTest(Base):
    __tablename__ = "psychometric_tests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("user_sessions.id"))
    dominant_type = Column(String)
    secondary_traits = Column(Text)
    confidence_score = Column(Integer)
    reasoning = Column(Text)
    top_careers = Column(Text)
    skill_paths = Column(Text)
    learning_roadmap = Column(Text)
    stream_recommendation = Column(Text, nullable=True)
    subject_recommendations = Column(Text, nullable=True)
    raw_responses = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("UserSession", back_populates="psychometric_tests")


class StudyPlan(Base):
    __tablename__ = "study_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("user_sessions.id"))
    title = Column(String)
    goal = Column(String)
    hours_per_day = Column(Integer, default=2)
    plan = Column(Text)  # JSON: daily_schedule, weekly_focus, tips
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("UserSession", back_populates="study_plans")


class ProfilePlan(Base):
    __tablename__ = "profile_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("user_sessions.id"))
    interests = Column(Text)
    goals = Column(Text)
    used_psychometric = Column(Integer, default=0)
    recommendations = Column(Text)  # JSON
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("UserSession", back_populates="profile_plans")


class ParentReport(Base):
    __tablename__ = "parent_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("user_sessions.id"))
    stats = Column(Text)  # JSON: the real activity numbers
    narrative = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("UserSession", back_populates="parent_reports")
