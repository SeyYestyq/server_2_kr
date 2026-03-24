from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class UserCreate(BaseModel):
    name:str 
    email: EmailStr 
    age: Optional[int] =Field(default=None, gt=0, description="Возраст пользователя")
    is_subscribed: Optional[bool] = False

class CommonHeaders(BaseModel):
    user_agent: str = Field(alias="user-agent")

    accept_language: str = Field(
        alias = "accept-language",
        pattern = r"^[a-zA-Z0-9\-,\.;=]+$",
        description = "Язык клиента" 
    )
    


