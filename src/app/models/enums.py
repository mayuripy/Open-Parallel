from enum import Enum

class CandidateResearchedMatchStatus(str, Enum):
    matched = "matched"
    not_matched = "not_matched"
    partial = "partial"

class CandidateResearchedStatus(str, Enum):
    generated = "generated"
    researching = "researching"
    done = "done"
    failed = "failed"
    skipped = "skipped"
