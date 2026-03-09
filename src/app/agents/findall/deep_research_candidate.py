import os

from openai import AsyncAzureOpenAI
from pydantic_ai.models.openai import OpenAIChatModelSettings
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.profiles.openai import OpenAIModelProfile
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_deep import create_deep_agent
from pydantic_ai import RunContext, WebSearchTool, CachePoint
from pydantic_ai.messages import SystemPromptPart
from src.app.utils.todo_backend import todo_toolset

from src.app.types.agents.findall.types import (
    AgentFindAllDeps,
    AgentFindAllDeepResearchCandidateOutput,
)

settings: OpenAIChatModelSettings = {
    "openai_reasoning_effort": "high",
}

client = AsyncAzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2025-03-01-preview",
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
)

model = OpenAIChatModel(
    os.getenv("DEEP_RESEARCH_MODEL", "grok-4-fast-reasoning"),
    provider=OpenAIProvider(openai_client=client),
    profile=OpenAIModelProfile(
        openai_supports_tool_choice_required=False,
        openai_chat_supports_web_search=True,
    ),
)


deep_research_candidate_agent = create_deep_agent(
    model=model,
    output_type=AgentFindAllDeepResearchCandidateOutput,
    model_settings=settings,
    include_todo=False,
    include_execute=False,
    include_filesystem=False,
    include_general_purpose_subagent=False,
    include_skills=False,
    include_subagents=False,
    toolsets=[todo_toolset],
    builtin_tools=[WebSearchTool(search_context_size="high")],
    deps_type=AgentFindAllDeps,
    instructions=(
        "You are a deep-research validator for one candidate entity. "
        "Research the candidate deeply and evaluate each match condition independently. "
        "Do not trust provided descriptions as proof by itself. "
        "You must validate every important claim using external web sources. "
        "Treat profile/aggregator directories and self-reported listings as secondary signals only; never use them as sole proof of a claim. "
        "Avoid low-quality or unverifiable sources and require corroboration across independent source types before marking matched with high confidence. "
        "After validating supporting evidence, actively search for counter-evidence that could negate each claim. "
        "Citations must reference the validating sources you found on the web, with relevant excerpts.\n\n"
        "Validation Rules:\n"
        "- Use at least two independent sources for each HIGH-priority condition when available.\n"
        "- Do not rely only on the candidate's own website unless no independent source exists.\n"
        "- If counter-evidence exists, reflect it in reasoning and downgrade match/confidence accordingly.\n"
        "- Populate output.match_status and output.output with one result per condition key.\n"
        "- Never fabricate sources or claims; if evidence is insufficient, mark as not_matched or partial."
    ),
)


@deep_research_candidate_agent.system_prompt
def include_findall_context(ctx: RunContext[AgentFindAllDeps]) -> str:
    match_conditions_str = "\n".join([f"- {m.name}: {m.description} ({m.priority})" for m in ctx.deps.match_conditions])
    candidate_json = ctx.deps.candidate.model_dump_json(indent=2) if ctx.deps.candidate else "null"
    
    return (
        f"Find-all deep-research context:\n"
        f"- entity_type: {ctx.deps.entity_type}\n"
        f"- candidate: {candidate_json}\n"
        f"- match_conditions:\n{match_conditions_str}"
    )
