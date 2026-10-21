
from typing import Any, Literal, TypedDict


QueryType = Literal[
    "personal_information",
    "general_advice",
    "daily_planning",
    "health_wellbeing",
    "emotional_support",
    "goal_routine_management",
    "real_time_information",
    "web_information",
    "safety_medical_emergency",
]


class LifelyState(TypedDict, total=False):
    # Request and session
    user_id: str
    conversation_id: str
    user_message: str

    # Node 1: ingest and initialize
    conversation_history: list[dict[str, Any]]
    session_context: dict[str, Any]

    # Node 2: query understanding
    query_type: QueryType
    extracted_entities: dict[str, Any]
    needs_profile: bool
    needs_memory: bool
    needs_current_context: bool
    needs_web_search: bool
    is_sensitive: bool
    is_emergency: bool
    classification_confidence: float

    # Later graph nodes
    retrieved_context: dict[str, Any]
    response: str
    new_facts: list[dict[str, Any]]
    flags: dict[str, Any]
    metadata: dict[str, Any]
