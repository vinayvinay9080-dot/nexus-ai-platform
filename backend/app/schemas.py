from pydantic import BaseModel, EmailStr, Field

class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
class LoginIn(BaseModel):
    email: EmailStr
    password: str
class WorkspaceIn(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    description: str = ""
class ProjectIn(BaseModel):
    workspace_id: str
    name: str = Field(min_length=2, max_length=180)
    goal: str = ""
class DocumentIn(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    content: str = Field(min_length=20, max_length=500_000)
    project_id: str | None = None
class SearchIn(BaseModel):
    query: str = Field(min_length=2, max_length=1000)
    limit: int = Field(default=5, ge=1, le=20)
class ChatIn(BaseModel):
    message: str = Field(min_length=2, max_length=8000)
    conversation_id: str | None = None
class TaskIn(BaseModel):
    instruction: str = Field(min_length=5, max_length=8000)
    project_id: str | None = None
    auto_execute: bool = False
class ApiKeyIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
