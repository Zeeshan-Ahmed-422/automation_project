from pydantic import BaseModel, EmailStr


class TaskRequest(BaseModel):
 query: str
 email: EmailStr