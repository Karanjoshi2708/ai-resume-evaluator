from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from resume_pars import MatchResult


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    created_at: datetime


class ResumeUploadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    created_at: datetime


class EvaluationRequest(BaseModel):
    resume_id: int
    job_description: str = Field(min_length=20, max_length=10000)


class EvaluationResponse(BaseModel):
    id: int
    resume_id: int
    filename: str
    job_description: str
    evaluation_result: MatchResult
    created_at: datetime


class EvaluationHistoryItem(BaseModel):
    id: int
    resume_id: int
    filename: str
    score: float
    created_at: datetime
