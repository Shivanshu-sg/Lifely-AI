
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.message import Message
from app.agent.state import LifelyState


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
