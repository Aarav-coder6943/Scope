from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class SessionCreate(BaseModel):
    student_name: str = "Explorer"
    student_class: Optional[int] = None
    location: Optional[str] = None
    curriculum: Optional[str] = None
    nickname: Optional[str] = None


class SessionResponse(BaseModel):
    id: str
    student_name: str
    student_class: Optional[int] = None
    location: Optional[str] = None
    curriculum: Optional[str] = None
    nickname: Optional[str] = None
    xp: int
    streak: int
    last_active: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class TextbookAnalysisResponse(BaseModel):
    id: int
    topic: str
    subtopics: list[str]
    concepts: list[str]
    keywords: list[str]
    difficulty: str
    raw_analysis: Optional[str] = None


class ObjectFocusRequest(BaseModel):
    session_id: str
    object_name: str


class ObjectFocusResponse(BaseModel):
    id: int
    object_name: str
    concepts: list[str]
    explanations: list[dict]
    real_world_examples: list[str]


class ChatRequest(BaseModel):
    session_id: str
    message: str
    mode: str = "inquiry"


class ChatResponse(BaseModel):
    reply: str
    mode: str
    xp_earned: int = 0


class MissionGenerateRequest(BaseModel):
    session_id: str
    concept: Optional[str] = None


class MissionResponse(BaseModel):
    id: int
    title: str
    description: str
    concept: str
    status: str
    xp_reward: int


class MissionEvaluateRequest(BaseModel):
    session_id: str
    mission_id: int
    notes: Optional[str] = None


class StoryRequest(BaseModel):
    session_id: str
    concept: Optional[str] = None


class StoryResponse(BaseModel):
    title: str
    story: str
    concept: str


class GameChallengeRequest(BaseModel):
    session_id: str
    game_type: str = "science_hunt"
    concept: Optional[str] = None


class GameChallengeResponse(BaseModel):
    challenge: str
    hints: list[str]
    xp_reward: int
    game_type: str


class TranslationRequest(BaseModel):
    session_id: str
    text: str
    target_language: str = "hindi"


class EnglishHelpRequest(BaseModel):
    session_id: str
    text: str
    help_type: str = "explain"


class ProgressResponse(BaseModel):
    xp: int
    streak: int
    concepts_learned: int
    missions_completed: int
    achievements: list[dict]
    recent_activity: list[dict]


class PsychometricQuestionResponse(BaseModel):
    questions: list[dict]


class PsychometricAnswerRequest(BaseModel):
    session_id: str
    answers: list[dict]


class PsychometricResultResponse(BaseModel):
    id: int
    dominant_type: str
    secondary_traits: list[str]
    confidence_score: int
    reasoning: str
    top_careers: list[dict]
    skill_paths: list[str]
    learning_roadmap: list[str]
    stream_recommendation: Optional[str] = None
    subject_recommendations: Optional[list[str]] = None


class ContextResponse(BaseModel):
    current_topic: Optional[str] = None
    keywords: list[str] = []
    textbook_concepts: list[str] = []
    chat_history_count: int = 0


class StudyPlanRequest(BaseModel):
    session_id: str
    goal: str
    hours_per_day: int = 2


class ProfileBuilderRequest(BaseModel):
    session_id: str
    interests: list[str] = []
    goals: list[str] = []
    use_psychometric: bool = True


class ParentReportResponse(BaseModel):
    id: int
    stats: dict
    narrative: str
    created_at: str
