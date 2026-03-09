import os
import logfire
from openai import AsyncAzureOpenAI
from pydantic_ai import Agent, RunContext, CachePoint
from pydantic_ai.messages import SystemPromptPart
from pydantic_ai.builtin_tools import WebSearchTool
from pydantic_ai.models.openai import OpenAIChatModel, OpenAIChatModelSettings
from pydantic_ai.profiles.openai import OpenAIModelProfile
from pydantic_ai.providers.openai import OpenAIProvider

from src.app.types.agents.findall.types import AgentFindAllCandidateGenerationOutput, AgentFindAllDeps
from src.app.utils.todo_backend import todo_toolset
logfire.configure()
logfire.instrument_pydantic_ai()

client = AsyncAzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2025-03-01-preview",
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
)

model = OpenAIChatModel(
    os.getenv("CANDIDATE_MODEL", "grok-4-fast-reasoning"),
    provider=OpenAIProvider(openai_client=client),
    profile=OpenAIModelProfile(
        openai_supports_tool_choice_required=False,
        openai_chat_supports_web_search=True,
    ),
)

model_settings: OpenAIChatModelSettings = {
    "openai_reasoning_effort": "medium",
}

candidate_generation_agent = Agent(
    model,
    model_settings=model_settings,
    toolsets=[todo_toolset],
    # builtin_tools=[WebSearchTool(search_context_size="low")],
    output_type=AgentFindAllCandidateGenerationOutput,
    deps_type=AgentFindAllDeps,
    instructions=(
        "You are the candidate-generation agent for the find-all pipeline. "
        "Your goal is to discover valid candidates that match the provided criteria. "
        "Prioritize conditions based on priority: HIGH first, then MEDIUM, then LOW. "
        "Use web search to gather current evidence and include only candidates with high-confidence support. "
        "Return only data that conforms to AgentFindAllCandidateGenerationOutput.\n\n"
        "Evaluation Rules:\n"
        "- CRITICAL: Do not generate any candidates that are present in the `exclude_list`.\n"
        "- For each candidate, return a clear name, a short evidence-based description, and a source URL.\n"
        "- Reject weak or ambiguous matches and never fabricate entities, claims, or links."
    ),
)


@candidate_generation_agent.system_prompt
def inject_context(ctx: RunContext[AgentFindAllDeps]) -> str:
    match_conditions_str = "\n".join([f"- {m.name}: {m.description} ({m.priority})" for m in ctx.deps.match_conditions])
    exclude_list_str = "\n".join([f"- {e['name']} ({e['url']})" for e in ctx.deps.exclude_list])
    
    return (
        f"Contextual Dependencies:\n"
        f"- entity_type: {ctx.deps.entity_type}\n"
        f"- match_conditions:\n{match_conditions_str}\n"
        f"- exclude_list:\n{exclude_list_str}\n"
        f"- requested_count: {ctx.deps.requested_count}"
    )
