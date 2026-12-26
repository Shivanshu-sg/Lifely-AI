from typing import Any

from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from app.agent.nodes import (
    context_assembly,
    context_retrieval,
    ingest_and_initialize,
    memory_extraction,
    post_processing,
    query_understanding,
    response_generation,
    route_after_safety_check,
    safety_check,
    redirect_response
)
from app.agent.state import LifelyState


def build_lifely_graph(
    *,
    db: Session,
    llm: Any = None,
    node2_prompt_version: str = "v1",
    node7_prompt_version: str = "v1",
    node9_prompt_version: str = "v1",
):
    """Build and compile the Lifely AI LangGraph workflow."""
    graph = StateGraph(LifelyState)

    # Register nodes
    graph.add_node(
        "ingest_and_initialize",
        lambda state: ingest_and_initialize(state, db=db),
    )
    graph.add_node(
        "query_understanding",
        lambda state: query_understanding(
            state, llm=llm, prompt_version=node2_prompt_version
        ),
    )
    graph.add_node("safety_check", safety_check)
    graph.add_node("redirect_response", redirect_response)
    graph.add_node(
        "context_retrieval",
        lambda state: context_retrieval(state, db=db),
    )
    graph.add_node("context_assembly", context_assembly)
    graph.add_node(
        "response_generation",
        lambda state: response_generation(
            state, llm=llm, prompt_version=node7_prompt_version
        ),
    )
    graph.add_node(
        "post_processing",
        lambda state: post_processing(state, db=db),
    )
    graph.add_node(
        "memory_extraction",
        lambda state: memory_extraction(
            state, db=db, llm=llm, prompt_version=node9_prompt_version
        ),
    )

    # Wire edges
    graph.add_edge(START, "ingest_and_initialize")
    graph.add_edge("ingest_and_initialize", "query_understanding")
    graph.add_edge("query_understanding", "safety_check")

    graph.add_conditional_edges(
        "safety_check",
        route_after_safety_check,
        {
            "redirect": "redirect_response",
            "continue": "context_retrieval",
        },
    )

    # Redirect branch
    graph.add_edge("redirect_response", "post_processing")

    # Main branch
    graph.add_edge("context_retrieval", "context_assembly")
    graph.add_edge("context_assembly", "response_generation")
    graph.add_edge("response_generation", "post_processing")
    graph.add_edge("post_processing", "memory_extraction")
    graph.add_edge("memory_extraction", END)

    return graph.compile()
