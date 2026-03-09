from pydantic_ai import Agent

from src.app.types.agents.findall.types import AgentFindAllDeps, AgentFindAllIngestOutput
from src.app.utils.todo_backend import todo_toolset

ingest_agent = Agent(
    model="azure:gpt-4.1-mini",
    output_type=AgentFindAllIngestOutput,
    deps_type=AgentFindAllDeps,
    toolsets=[todo_toolset],
    instructions=(
        "You are a query-ingest agent for a find-all workflow. "
        "Given deps.query, normalize the raw user text into strict structured output. "
        "Extract one `entity_type` and a `match_conditions` array. "
        "For each match condition, provide: "
        "`name` as the canonical field, "
        "`description` as the normalized value/context plus search-ready enrichment hints "
        "(include synonym expansions and Boolean intent such as OR groups when useful), "
        "and `priority` as strictness (`HIGH` strict, `MEDIUM` preferred, `LOW` optional). "
        "Focus on high-recall retrieval prep while staying faithful to user intent. "
        "Return only data that conforms to AgentFindAllIngestOutput."
    ),
)
