from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class ExternalSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


class EmailContaResponse(ExternalSchema):
    email: str


class GitHubMemberResponse(ExternalSchema):
    time: str
    email: str
    ja_era_membro: bool


class ChatMemberResponse(ExternalSchema):
    id: str
    email: str


class CloudAssignmentResponse(ExternalSchema):
    id: str
    email: str
    papel: str = Field(min_length=1)
