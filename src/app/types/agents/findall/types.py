from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field, HttpUrl, RootModel
from pydantic_deep.deps import DeepAgentDeps


@dataclass
class AgentFindAllDeps(DeepAgentDeps):
    query: Optional[str] = None
    entity_type: Optional[str] = None
    match_conditions: List["AgentFindAllIngestMatchCondition"] = field(default_factory=list)
    match_limit: int = 10
    exclude_list: List[Dict[str, str]] = field(default_factory=list)
    candidate: Optional["AgentFindAllCandidate"] = None
    requested_count: Optional[int] = None


class AgentFindAllIngestInputDeps(BaseModel):
    query: str = Field(
        ...,
        description="Raw user query that must be normalized by an LLM into a strict JSON extraction of `entity_type` and `match_conditions`, then enriched into search-ready synonym and Boolean variants."
    )

class EnumAgentFindAllIngestMatchConditionPriority(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class AgentFindAllIngestMatchCondition(BaseModel):
    name: str = Field(
        ...,
        description="Machine-readable check name in snake_case that includes field + context + `_check` suffix (for example `location_california_check`, `khosla_ventures_portfolio_check`, or `founded_after_2020_check`). Never return generic names like `location`."
    )
    description: str = Field(
        ...,
        description="Human-readable requirement statement for the check, written as a clear condition that can be evaluated."
    )
    priority: EnumAgentFindAllIngestMatchConditionPriority = Field(
        ...,
        description="Constraint strictness for this check: `HIGH` for mandatory, `MEDIUM` for preferred, and `LOW` for optional."
    )

class AgentFindAllIngestOutput(BaseModel):
    match_limit: int = Field(
        ...,
        description="The count of entities the user wants. If not specified, the default value should be considered as 10."
    )
    entity_type: str = Field(
        ...,
        description="Lower case primary entity class extracted from the normalized query JSON (for example `companies`) and used to scope enrichment and retrieval.",
        examples=["companies", "leads", "drugs"]
    )
    match_conditions: List[AgentFindAllIngestMatchCondition] = Field(
        ...,
        description="List of concrete check conditions extracted from the query. Each item must include contextual `name`, clear `description`, and `priority`.",
        examples=[
            {
                "name": "khosla_ventures_portfolio_check",
                "description": "Company must be a portfolio company of Khosla Ventures.",
                "priority": "HIGH"
            },
            {
                "name": "founded_after_2020_check",
                "description": "Company must have been founded after 2020.",
                "priority": "HIGH"
            },
            {
                "name": "location_california_check",
                "description": "Company must be located in California.",
                "priority": "HIGH"
            }
        ]
    )

class AgentFindAllCandidate(BaseModel):
    name: str = Field(
        ...,
        description="Display name of the discovered candidate entity (for example the company name)."
    )
    description: str = Field(
        ...,
        description="Short evidence-backed summary explaining why this candidate matches the requested conditions."
    )
    url: str = Field(
        ...,
        description="The URL of the entity."
    )


class AgentFindAllCandidateGenerationOutput(BaseModel):
    entity_type: str = Field(
        ...,
        description="Entity class for generated candidates in lower case (for example `companies`)."
    )
    candidates: List[AgentFindAllCandidate] = Field(
        ...,
        description="List of generated candidates with concise rationale and source reference for each item."
    )

class Citation(BaseModel):
    title: str
    url: HttpUrl
    excerpts: List[str]


class BasisItem(BaseModel):
    field: str
    citations: List[Citation]
    reasoning: str
    confidence: str  # consider Literal["low", "medium", "high"] if controlled



class MatchConditionResult(BaseModel):
    value: str
    type: str = Field(default="match_condition")
    is_matched: bool


class MatchOutput(RootModel[Dict[str, MatchConditionResult]]):
    """
    Dynamic dictionary because keys like:
    - khosla_ventures_portfolio_check
    - founded_after_2020_check
    are generated at runtime.
    """
    pass


class AgentFindAllDeepResearchCandidateOutput(BaseModel):
    name: str
    url: HttpUrl
    description: Optional[str]
    match_status: Literal["matched", "not_matched", "partial"]

    output: MatchOutput
    basis: List[BasisItem]
