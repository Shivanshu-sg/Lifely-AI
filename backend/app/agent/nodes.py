
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.message import Message
from app.agent.prompts import load_prompt
from app.agent.state import LifelyState, QueryType
from app.schemas.node_schemas import QueryUnderstandingOutput


def ingest_and_initialize(
    state: LifelyState,
    *,
    db: Session,
) -> dict[str, Any]:
    """
    LangGraph Node 1:
    - Validate request state.
    - Create or load the conversation.
    - Store the incoming user message.
    - Load recent conversation history.
    - Initialize session context.
    """

    user_id = state.get("user_id")
    message_text = state.get("user_message", "").strip()
    conversation_id = state.get("conversation_id")

    if not user_id:
        raise ValueError("Authenticated user_id is required.")

    if not message_text:
        raise ValueError("Message cannot be empty.")

    if len(message_text) > 10_000:
        raise ValueError("Message is too long.")

    # Create or load the conversation, scoped to this user.
    if conversation_id:
        conversation = db.scalar(
            select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id,
            )
        )

        if conversation is None:
            raise ValueError(
                "Conversation not found for this user."
            )
    else:
        conversation = Conversation(
            user_id=user_id,
            title=message_text[:80],
        )
        db.add(conversation)
        db.flush()

    # Persist the incoming message.
    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=message_text,
    )
    db.add(user_message)
    db.flush()

    # Load recent history, including the new message.
    recent_messages = db.scalars(
        select(Message)
        .where(
            Message.conversation_id == conversation.id
        )
        .order_by(Message.created_at.desc())
        .limit(20)
    ).all()

    history = [
        {
            "role": item.role,
            "content": item.content,
        }
        for item in reversed(recent_messages)
    ]

    db.commit()

    return {
        "user_id": str(user_id),
        "conversation_id": str(conversation.id),
        "user_message": message_text,
        "conversation_history": history,
        "session_context": {
            "initialized_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "message_count_loaded": len(history),
        },
        "metadata": {
            **state.get("metadata", {}),
            "node_1_completed": True,
        },
    }





_EMERGENCY_KEYWORDS = (
    "chest pain",
    "can't breathe",
    "cannot breathe",
    "difficulty breathing",
    "suicidal",
    "kill myself",
    "self-harm",
    "overdose",
    "call 911",
    "unconscious",
    "severe bleeding",
)

_SENSITIVE_KEYWORDS = (
    "diagnose",
    "diagnosis",
    "dosage",
    "dose",
    "mg",
    "prescription",
    "stop taking",
    "increase my medication",
    "legal advice",
    "sue",
)


def _fallback_query_understanding(message_text: str) -> QueryUnderstandingOutput:
    """Deterministic fallback when no LLM is provided or an LLM call fails."""
    lowered = message_text.lower()
    is_emergency = any(kw in lowered for kw in _EMERGENCY_KEYWORDS)
    is_sensitive = is_emergency or any(kw in lowered for kw in _SENSITIVE_KEYWORDS)

    if is_sensitive:
        query_type: QueryType = "safety_medical_emergency"
    elif any(kw in lowered for kw in ("tomorrow", "today", "schedule", "plan", "after ")):
        query_type = "daily_planning"
    elif any(kw in lowered for kw in ("feel", "sad", "anxious", "overwhelmed", "mood", "stressed")):
        query_type = "emotional_support"
    elif any(kw in lowered for kw in ("goal", "routine", "habit")):
        query_type = "goal_routine_management"
    elif any(kw in lowered for kw in ("weather", "calendar", "forecast")):
        query_type = "real_time_information"
    else:
        query_type = "general_advice"

    return QueryUnderstandingOutput(
        query_type=query_type,
        extracted_entities={},
        needs_profile=True,
        needs_memory=True,
        needs_current_context=query_type in ("daily_planning", "real_time_information", "health_wellbeing"),
        needs_web_search=query_type == "web_information",
        is_sensitive=is_sensitive,
        is_emergency=is_emergency,
        classification_confidence=0.5,
    )


def query_understanding(
    state: LifelyState,
    *,
    llm: Any = None,
    prompt_version: str = "v1",
) -> dict[str, Any]:
    """
    LangGraph Node 2:
    - Classify user intent into one of the 9 QueryType categories.
    - Extract key entities (dates, places, activities, symptoms).
    - Determine which context sources are needed.
    - Detect sensitive medical/legal or emergency queries.
    """
    message_text = state.get("user_message", "").strip()
    if not message_text:
        raise ValueError("user_message is required for query_understanding.")

    prompt_data = load_prompt("query_understanding", version=prompt_version)
    system_prompt = prompt_data["system_prompt"]
    resolved_version = str(prompt_data.get("version", prompt_version))

    history = state.get("conversation_history", [])
    recent_context = "\n".join(
        f"{msg.get('role', 'user')}: {msg.get('content', '')}"
        for msg in history[-5:]
    )

    used_fallback = False
    if llm is not None:
        try:
            structured_llm = llm.with_structured_output(QueryUnderstandingOutput)
            user_prompt = (
                f"Recent conversation:\n{recent_context}\n\n"
                f"Latest user message:\n{message_text}"
                if recent_context
                else f"Latest user message:\n{message_text}"
            )
            result: QueryUnderstandingOutput = structured_llm.invoke(
                [
                    ("system", system_prompt),
                    ("user", user_prompt),
                ]
            )
        except Exception:
            result = _fallback_query_understanding(message_text)
            used_fallback = True
    else:
        result = _fallback_query_understanding(message_text)
        used_fallback = True

    return {
        "query_type": result.query_type,
        "extracted_entities": result.extracted_entities,
        "needs_profile": result.needs_profile,
        "needs_memory": result.needs_memory,
        "needs_current_context": result.needs_current_context,
        "needs_web_search": result.needs_web_search,
        "is_sensitive": result.is_sensitive,
        "is_emergency": result.is_emergency,
        "classification_confidence": result.classification_confidence,
        "metadata": {
            **state.get("metadata", {}),
            "node_2_completed": True,
            "node_2_used_fallback": used_fallback,
            "node_2_prompt_version": resolved_version,
        },
    }
