from pydantic import BaseModel, Field
from backend.app.agent.state import QueryType
from typing import Any


class QueryUnderstandingOutput(BaseModel):
    """Structured output schema for Node 2 (Query Understanding)."""

    query_type: QueryType = Field(
        description="Primary intent category of the user's message."
    )
    extracted_entities: dict[str, Any] = Field(
        default_factory=dict,
        description="Key entities such as dates, times, places, activities, and symptoms.",
    )
    needs_profile: bool = Field(
        default=True,
        description="Whether structured user profile data is needed.",
    )
    needs_memory: bool = Field(
        default=True,
        description="Whether long-term semantic memory retrieval is needed.",
    )
    needs_current_context: bool = Field(
        default=False,
        description="Whether today's check-in, mood, or calendar/weather context is needed.",
    )
    needs_web_search: bool = Field(
        default=False,
        description="Whether external web/place/accessibility search is needed.",
    )
    is_sensitive: bool = Field(
        default=False,
        description="True if the query asks for medical diagnosis, medication dosage, or legal advice.",
    )
    is_emergency: bool = Field(
        default=False,
        description="True if the query indicates an urgent medical or safety emergency.",
    )
    classification_confidence: float = Field(
        default=0.8,
        ge=0.0,
        le=1.0,
        description="Confidence score between 0.0 and 1.0.",
    )