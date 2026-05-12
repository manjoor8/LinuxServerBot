from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime

class ServerBase(BaseModel):
    name: str
    host: str
    port: int = 22
    username: str
    auth_type: str = 'password'
    distro: Optional[str] = None

class ServerCreate(ServerBase):
    password: Optional[str] = None
    private_key: Optional[str] = None

class ServerUpdate(BaseModel):
    name: Optional[str] = None
    host: Optional[str] = None
    port: Optional[int] = None
    username: Optional[str] = None
    password: Optional[str] = None
    private_key: Optional[str] = None
    auth_type: Optional[str] = None
    distro: Optional[str] = None

class ServerResponse(ServerBase):
    id: int
    os_info: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class AgentRequest(BaseModel):
    server_id: int
    prompt: str

class AgentResponse(BaseModel):
    commands: List[str]
    explanation: str
    output: str
    status: str
    blocked_commands: List[str]

class AuditLogResponse(BaseModel):
    id: int
    server_id: Optional[int]
    server_name: Optional[str]
    user_prompt: str
    generated_command: Optional[str]
    command_output: Optional[str]
    status: str
    llm_tokens_used: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
