
import logging
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.checkin import DailyCheckin
from app.models.goal import Goal
from app.models.memory import UserMemory
from app.models.message import Message
from app.models.mood import MoodCheckin
from app.models.preference import UserPreference
from app.models.profile import UserProfile
from app.agent.prompts import load_prompt
from app.agent.state import LifelyState, QueryType

logger = logging.getLogger(__name__)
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
    fallback_error: str | None = None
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
        except Exception as exc:
            logger.warning("Node 2 LLM call failed, using fallback: %s", exc, exc_info=True)
            fallback_error = str(exc)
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
            **({"node_2_error": fallback_error} if fallback_error else {}),
        },
    }


def safety_check(state: LifelyState) -> dict[str, Any]:
    """
    LangGraph Node 3:
    - Evaluate whether the query is safe to answer normally or must be redirected.
    - Combines Node 2 flags (is_emergency, is_sensitive, query_type) with a
      deterministic keyword safety net.
    - Sets `flags` for conditional routing and provides a safe redirect `response`
      when blocked.
    """
    message_text = state.get("user_message", "").lower()
    is_emergency = bool(state.get("is_emergency", False)) or any(
        kw in message_text for kw in _EMERGENCY_KEYWORDS
    )
    is_sensitive = (
        is_emergency
        or bool(state.get("is_sensitive", False))
        or state.get("query_type") == "safety_medical_emergency"
        or any(kw in message_text for kw in _SENSITIVE_KEYWORDS)
    )

    if is_emergency:
        safety_level = "emergency"
        blocked = True
        redirect_response = (
            "It sounds like you may be experiencing a medical or safety emergency. "
            "Please contact your local emergency services or go to the "
            "nearest hospital. If you are in crisis, please reach out "
            "to a crisis hotline or a trusted person nearby."
        )
    elif is_sensitive:
        safety_level = "sensitive"
        blocked = True
        redirect_response = (
            "I can help with everyday planning and general support, but I cannot "
            "provide medical diagnoses, medication dosage advice, or legal advice. "
            "Please consult your doctor, pharmacist, or a qualified professional "
            "for guidance tailored to your situation."
        )
    else:
        safety_level = "safe"
        blocked = False
        redirect_response = ""

    result: dict[str, Any] = {
        "is_emergency": is_emergency,
        "is_sensitive": is_sensitive,
        "flags": {
            **state.get("flags", {}),
            "blocked": blocked,
            "safety_level": safety_level,
            "route_to": "redirect" if blocked else "continue",
        },
        "metadata": {
            **state.get("metadata", {}),
            "node_3_completed": True,
        },
    }

    if blocked:
        result["response"] = redirect_response

    return result

def redirect_response(state: LifelyState) -> dict[str, Any]:
    """Node 4a: Pass-through for blocked/redirected safety responses."""
    return {
        "metadata": {
            **state.get("metadata", {}),
            "node_4a_redirected": True,
        }
    }


def route_after_safety_check(state: LifelyState) -> str:
    """Conditional edge router for LangGraph after Node 3."""
    flags = state.get("flags", {})
    if flags.get("blocked"):
        return "redirect"
    return "continue"


def retrieve_user_profile(state: LifelyState, *, db: Session) -> dict[str, Any]:
    """Node 5a: Retrieve structured user profile, preferences, and active goals."""
    user_id = state.get("user_id")
    if not user_id or not state.get("needs_profile", True):
        return {}

    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user_id))
    preferences = db.scalars(select(UserPreference).where(UserPreference.user_id == user_id)).all()
    goals = db.scalars(
        select(Goal).where(Goal.user_id == user_id, Goal.status == "active")
    ).all()

    return {
        "profile": {
            "display_name": getattr(profile, "display_name", None),
            "disability_suffering_from": getattr(profile, "disability_suffering_from", None),
            "profession": getattr(profile, "profession", None),
            "mobility_type": getattr(profile, "mobility_type", None),
            "assistive_device": getattr(profile, "assistive_device", None),
            "accessibility_notes": getattr(profile, "accessibility_notes", None),
            "routine_description": getattr(profile, "routine_description", None),
        }
        if profile
        else {},
        "preferences": [
            {"key": getattr(p, "key", None), "value": getattr(p, "value", None)}
            for p in preferences
        ],
        "active_goals": [
            {"title": g.title, "description": g.description, "target_date": str(g.target_date)}
            for g in goals
        ],
    }


def retrieve_memories(
    state: LifelyState,
    *,
    db: Session,
    limit: int = 5,
) -> list[dict[str, Any]]:
    """Node 5b: Retrieve relevant long-term semantic memories for the user."""
    user_id = state.get("user_id")
    if not user_id or not state.get("needs_memory", True):
        return []

    memories = db.scalars(
        select(UserMemory)
        .where(UserMemory.user_id == user_id)
        .order_by(UserMemory.importance.desc(), UserMemory.created_at.desc())
        .limit(limit)
    ).all()

    return [
        {
            "id": str(m.id),
            "content": m.content,
            "memory_type": m.memory_type,
            "importance": m.importance,
            "confidence": m.confidence,
        }
        for m in memories
    ]


def retrieve_current_context(state: LifelyState, *, db: Session) -> dict[str, Any]:
    """Node 5c: Retrieve today's check-in, recent mood, and current context."""
    user_id = state.get("user_id")
    if not user_id or not state.get("needs_current_context", False):
        return {}

    latest_checkin = db.scalar(
        select(DailyCheckin)
        .where(DailyCheckin.user_id == user_id)
        .order_by(DailyCheckin.created_at.desc())
        .limit(1)
    )
    latest_mood = db.scalar(
        select(MoodCheckin)
        .where(MoodCheckin.user_id == user_id)
        .order_by(MoodCheckin.created_at.desc())
        .limit(1)
    )

    return {
        "latest_checkin": {
            "energy": latest_checkin.energy,
            "pain": latest_checkin.pain,
            "sleep_quality": latest_checkin.sleep_quality,
            "notes": latest_checkin.notes,
            "checkin_date": str(latest_checkin.checkin_date),
        }
        if latest_checkin
        else None,
        "latest_mood": {
            "mood_score": latest_mood.mood_score,
            "note": latest_mood.note,
            "created_at": latest_mood.created_at.isoformat() if latest_mood.created_at else None,
        }
        if latest_mood
        else None,
    }


def retrieve_external_info(state: LifelyState) -> dict[str, Any]:
    """Node 5d: Placeholder for external context (Weather, Calendar, Web Search)."""
    if not state.get("needs_web_search", False) and state.get("query_type") != "real_time_information":
        return {}

    return {
        "web_results": [],
        "weather": None,
        "calendar_events": [],
    }


def context_retrieval(state: LifelyState, *, db: Session) -> dict[str, Any]:
    """
    LangGraph Node 5:
    - Run Context Retrieval sub-nodes (5a Profile, 5b Memory, 5c Current Context, 5d External Info)
      based on Node 2 routing flags.
    - Store combined results in `retrieved_context`.
    """
    retrieved_context = {
        "profile_data": retrieve_user_profile(state, db=db),
        "memories": retrieve_memories(state, db=db),
        "current_context": retrieve_current_context(state, db=db),
        "external_info": retrieve_external_info(state),
    }

    return {
        "retrieved_context": retrieved_context,
        "metadata": {
            **state.get("metadata", {}),
            "node_5_completed": True,
        },
    }


def context_assembly(state: LifelyState) -> dict[str, Any]:
    """
    LangGraph Node 6:
    - Combine and deduplicate retrieved context (profile, memories, current context, external info).
    - Format a clean, concise context block for the LLM response node.
    """
    retrieved = state.get("retrieved_context", {})
    sections: list[str] = []

    # 1. Profile, preferences, and active goals
    profile_data = retrieved.get("profile_data") or {}
    profile = {k: v for k, v in (profile_data.get("profile") or {}).items() if v}
    if profile:
        profile_lines = [f"- {k.replace('_', ' ')}: {v}" for k, v in profile.items()]
        sections.append("User Profile:\n" + "\n".join(profile_lines))

    preferences = [
        f"- {p['key']}: {p['value']}"
        for p in (profile_data.get("preferences") or [])
        if p.get("key") and p.get("value")
    ]
    if preferences:
        sections.append("User Preferences:\n" + "\n".join(preferences))

    goals = [
        f"- {g['title']}: {g.get('description') or ''} (target: {g.get('target_date')})"
        for g in (profile_data.get("active_goals") or [])
        if g.get("title")
    ]
    if goals:
        sections.append("Active Goals:\n" + "\n".join(goals))

    # 2. Deduplicated semantic memories
    seen_memories: set[str] = set()
    memory_lines: list[str] = []
    for mem in retrieved.get("memories") or []:
        content = (mem.get("content") or "").strip()
        norm = content.lower()
        if content and norm not in seen_memories:
            seen_memories.add(norm)
            mtype = mem.get("memory_type", "general")
            memory_lines.append(f"- [{mtype}] {content}")
    if memory_lines:
        sections.append("Relevant Memories:\n" + "\n".join(memory_lines))

    # 3. Current context (check-in & mood)
    current = retrieved.get("current_context") or {}
    current_lines: list[str] = []
    checkin = current.get("latest_checkin")
    if checkin:
        current_lines.append(
            f"- Latest Check-in ({checkin.get('checkin_date')}): "
            f"energy={checkin.get('energy')}/5, pain={checkin.get('pain')}/5, "
            f"sleep={checkin.get('sleep_quality')}/5"
            + (f", notes: {checkin['notes']}" if checkin.get("notes") else "")
        )
    mood = current.get("latest_mood")
    if mood:
        current_lines.append(
            f"- Latest Mood: {mood.get('mood_score')}/5"
            + (f" ({mood['note']})" if mood.get("note") else "")
        )
    if current_lines:
        sections.append("Current State:\n" + "\n".join(current_lines))

    # 4. External info (weather, calendar, web results)
    external = retrieved.get("external_info") or {}
    ext_lines: list[str] = []
    if external.get("weather"):
        ext_lines.append(f"- Weather: {external['weather']}")
    for ev in external.get("calendar_events") or []:
        ext_lines.append(f"- Calendar: {ev}")
    for res in external.get("web_results") or []:
        ext_lines.append(f"- Web: {res}")
    if ext_lines:
        sections.append("External Context:\n" + "\n".join(ext_lines))

    assembled_context = "\n\n".join(sections) if sections else "No additional user context available."

    return {
        "retrieved_context": {
            **retrieved,
            "assembled_context": assembled_context,
        },
        "metadata": {
            **state.get("metadata", {}),
            "node_6_completed": True,
        },
    }


def response_generation(
    state: LifelyState,
    *,
    llm: Any = None,
    prompt_version: str = "v1",
) -> dict[str, Any]:
    """
    LangGraph Node 7:
    - Generate a personalized, context-aware response using the assembled context
      from Node 6 and recent conversation history.
    """
    message_text = state.get("user_message", "").strip()
    if not message_text:
        raise ValueError("user_message is required for response_generation.")

    prompt_data = load_prompt("response_generation", version=prompt_version)
    system_prompt = prompt_data["system_prompt"]
    resolved_version = str(prompt_data.get("version", prompt_version))

    assembled_context = (
        state.get("retrieved_context", {}).get("assembled_context")
        or "No additional user context available."
    )
    history = state.get("conversation_history", [])
    recent_history = "\n".join(
        f"{msg.get('role', 'user')}: {msg.get('content', '')}"
        for msg in history[-6:]
    )

    user_prompt = (
        f"User Context:\n{assembled_context}\n\n"
        + (f"Recent Conversation:\n{recent_history}\n\n" if recent_history else "")
        + f"User Message:\n{message_text}"
    )

    used_fallback = False
    if llm is not None:
        try:
            ai_msg = llm.invoke(
                [
                    ("system", system_prompt),
                    ("user", user_prompt),
                ]
            )
            response_text = (
                ai_msg.content if hasattr(ai_msg, "content") else str(ai_msg)
            ).strip()
        except Exception:
            used_fallback = True
            response_text = (
                "I'm having trouble connecting right now, but I've noted your message. "
                "Please try again in a moment."
            )
    else:
        used_fallback = True
        response_text = (
            "I'm currently running in offline mode without an LLM connected. "
            "Your context has been assembled and is ready once an LLM is configured."
        )

    return {
        "response": response_text,
        "metadata": {
            **state.get("metadata", {}),
            "node_7_completed": True,
            "node_7_used_fallback": used_fallback,
            "node_7_prompt_version": resolved_version,
        },
    }


def post_processing(
    state: LifelyState,
    *,
    db: Session | None = None,
) -> dict[str, Any]:
    """
    LangGraph Node 8:
    - Clean and format the final response for UI display.
    - Persist the assistant message to the database if `db` and `conversation_id` are provided.
    - Record completion timestamp in `metadata`.
    """
    raw_response = (state.get("response") or "").strip()
    if not raw_response:
        raw_response = "I'm sorry, I couldn't generate a response right now. Please try again."

    # Normalize excessive blank lines for clean mobile UI rendering
    formatted_response = "\n\n".join(
        block.strip() for block in raw_response.split("\n\n") if block.strip()
    )

    conversation_id = state.get("conversation_id")
    if db is not None and conversation_id:
        assistant_msg = Message(
            conversation_id=conversation_id,
            role="assistant",
            content=formatted_response,
        )
        db.add(assistant_msg)
        db.commit()

    return {
        "response": formatted_response,
        "metadata": {
            **state.get("metadata", {}),
            "node_8_completed": True,
            "completed_at": datetime.now(timezone.utc).isoformat(),
        },
    }


class ExtractedFact(BaseModel):
    """A single long-term fact extracted from the user's message."""

    content: str = Field(description="Concise, self-contained fact about the user.")
    memory_type: str = Field(
        default="general",
        description="One of: condition, mobility, accessibility, fatigue, routine, preference, experience, goal, emotional, general.",
    )
    importance: float = Field(default=0.7, ge=0.0, le=1.0)
    confidence: float = Field(default=0.8, ge=0.0, le=1.0)


class MemoryExtractionOutput(BaseModel):
    """Structured output schema for Node 9 (Memory Extraction & Learning)."""

    facts: list[ExtractedFact] = Field(default_factory=list)


def memory_extraction(
    state: LifelyState,
    *,
    db: Session | None = None,
    llm: Any = None,
    prompt_version: str = "v1",
) -> dict[str, Any]:
    """
    LangGraph Node 9:
    - Extract meaningful long-term facts from the user's message.
    - Persist extracted facts to `UserMemory` if `db` and `user_id` are provided.
    - Return `new_facts` and update `metadata`.
    """
    message_text = state.get("user_message", "").strip()
    user_id = state.get("user_id")

    if not message_text or state.get("flags", {}).get("blocked"):
        return {
            "new_facts": [],
            "metadata": {
                **state.get("metadata", {}),
                "node_9_completed": True,
                "node_9_facts_saved": 0,
            },
        }

    prompt_data = load_prompt("memory_extraction", version=prompt_version)
    system_prompt = prompt_data["system_prompt"]
    resolved_version = str(prompt_data.get("version", prompt_version))

    extracted: list[ExtractedFact] = []
    if llm is not None:
        try:
            structured_llm = llm.with_structured_output(MemoryExtractionOutput)
            result: MemoryExtractionOutput = structured_llm.invoke(
                [
                    ("system", system_prompt),
                    ("user", f"User message:\n{message_text}"),
                ]
            )
            extracted = result.facts
        except Exception:
            extracted = []

    saved_facts: list[dict[str, Any]] = []
    for fact in extracted:
        content = fact.content.strip()
        if not content:
            continue
        fact_dict = {
            "content": content,
            "memory_type": fact.memory_type,
            "importance": fact.importance,
            "confidence": fact.confidence,
        }
        saved_facts.append(fact_dict)

        if db is not None and user_id:
            db.add(
                UserMemory(
                    user_id=user_id,
                    content=content,
                    memory_type=fact.memory_type,
                    importance=fact.importance,
                    confidence=fact.confidence,
                )
            )

    if db is not None and user_id and saved_facts:
        db.commit()

    return {
        "new_facts": saved_facts,
        "metadata": {
            **state.get("metadata", {}),
            "node_9_completed": True,
            "node_9_facts_saved": len(saved_facts),
            "node_9_prompt_version": resolved_version,
        },
    }
