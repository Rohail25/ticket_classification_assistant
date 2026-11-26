from typing import Literal
from pydantic import BaseModel, Field, field_validator, ConfigDict

Category = Literal[
    "Account Access", "Wi-Fi and Network", "Email and Calendar",
    "Learning Platform", "Software Installation", "Hardware and Devices",
    "Student Portal", "Printing Services", "Cybersecurity Concern",
    "Classroom Technology"
]
ALLOWED_CATEGORIES = list(Category.__args__)

class AnalyzeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ticket: str = Field(..., min_length=1, max_length=5000)
    prompt_version: Literal["v1", "v2"] = "v2"
    simulate_failure: bool = False

    @field_validator("ticket")
    @classmethod
    def ticket_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Ticket text cannot be blank.")
        return value.strip()

class TicketResult(BaseModel):
    category: Category
    summary: str = Field(..., min_length=1, max_length=300)
    prompt_version: Literal["v1", "v2"]
    mode: Literal["mock"]
    needs_human_review: bool = True

    @field_validator("summary")
    @classmethod
    def summary_is_one_sentence_and_short(cls, value: str) -> str:
        value = value.strip()
        if len(value.split()) > 35:
            raise ValueError("Summary must contain no more than 35 words.")
        if not value:
            raise ValueError("Summary cannot be blank.")
        if value.count(".") + value.count("!") + value.count("?") > 1:
            raise ValueError("Summary must be one sentence.")
        return value
