"""
Data models for KnowledgeBridge application.
"""

from typing import List, Dict, Optional
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum


class ExpertStatus(str, Enum):
    """Expert status enumeration."""
    ACTIVE = "active"
    OFFLINE = "offline"
    IN_MEETING = "in_meeting"
    OFFBOARDED = "offboarded"
    BUSY = "busy"


class InteractionType(str, Enum):
    """Type of interaction with knowledge."""
    QUESTION = "question"
    SOLUTION = "solution"
    DOCUMENTATION = "documentation"
    ENDORSEMENT = "endorsement"
    DISCUSSION = "discussion"


@dataclass
class Expert:
    """Expert/Employee data model."""
    id: str
    name: str
    email: str
    department: str
    status: ExpertStatus = ExpertStatus.ACTIVE
    availability: Optional[str] = None  # "available", "in_meeting", "busy"
    calendar_status: Optional[str] = None
    slack_status: Optional[str] = None
    expertise_areas: List[str] = field(default_factory=list)
    endorsement_count: int = 0
    offboarded_date: Optional[datetime] = None


@dataclass
class KnowledgeInteraction:
    """Knowledge interaction data model."""
    id: str
    expert_id: str
    topic: str
    content: str
    interaction_type: InteractionType
    timestamp: datetime
    source: str  # "slack", "jira", "documentation", etc.
    thread_id: Optional[str] = None
    document_id: Optional[str] = None
    sentiment_score: Optional[float] = None  # -1 to 1, negative=question, positive=solution
    outcome_score: Optional[float] = None  # 0 to 1, how successful/resolved
    linked_expert_ids: List[str] = field(default_factory=list)  # Experts who interacted in this thread


@dataclass
class Endorsement:
    """Endorsement/verification data model."""
    id: str
    expert_id: str  # The expert being endorsed
    endorser_id: str  # The person giving the endorsement
    topic: str
    timestamp: datetime
    verification_text: Optional[str] = None


@dataclass
class ExpertiseScore:
    """Expertise score for an expert on a topic."""
    expert_id: str
    topic: str
    score: float  # Overall expertise score
    recency_score: float  # Based on how recent the interactions are
    solution_score: float  # Based on providing solutions vs asking questions
    endorsement_score: float  # Based on endorsements
    interaction_count: int
    last_interaction_date: Optional[datetime] = None


@dataclass
class KnowledgeGap:
    """Knowledge gap/topic sovereignty alert."""
    topic: str
    document_count: int
    active_expert_count: int
    risk_level: str  # "low", "medium", "high", "critical"
    offboarded_expert_ids: List[str] = field(default_factory=list)
    recommended_action: Optional[str] = None


@dataclass
class ExpertRecommendation:
    """Expert recommendation result."""
    expert: Expert
    expertise_score: ExpertiseScore
    availability_status: str
    summary_points: List[str] = field(default_factory=list)  # 3-bullet point summary
    is_apprentice: bool = False  # True if this is a "closest apprentice" for offboarded expert
    original_expert_id: Optional[str] = None  # If apprentice, the offboarded expert's ID
