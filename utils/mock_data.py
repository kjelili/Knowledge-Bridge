"""
Mock data for KnowledgeBridge demonstration.
In production, this would be replaced with actual data from Slack/Jira/etc.
"""

from datetime import datetime, timedelta
from utils.data_models import (
    Expert, KnowledgeInteraction, Endorsement,
    ExpertStatus, InteractionType
)


def create_mock_experts() -> list[Expert]:
    """Create mock experts for demonstration."""
    return [
        Expert(
            id="expert_001",
            name="Sarah Chen",
            email="sarah.chen@company.com",
            department="Engineering",
            status=ExpertStatus.ACTIVE,
            availability="available",
            calendar_status="available",
            slack_status="active",
            expertise_areas=["AWS Billing", "Cloud Infrastructure", "DevOps"],
            endorsement_count=15
        ),
        Expert(
            id="expert_002",
            name="John Martinez",
            email="john.martinez@company.com",
            department="Engineering",
            status=ExpertStatus.IN_MEETING,
            availability="in_meeting",
            calendar_status="busy",
            slack_status="away",
            expertise_areas=["AWS Billing", "Cost Optimization"],
            endorsement_count=22
        ),
        Expert(
            id="expert_003",
            name="Emily Johnson",
            email="emily.johnson@company.com",
            department="Sales",
            status=ExpertStatus.ACTIVE,
            availability="available",
            calendar_status="available",
            slack_status="active",
            expertise_areas=["Legacy API", "Product Integration"],
            endorsement_count=8
        ),
        Expert(
            id="expert_004",
            name="Michael Brown",
            email="michael.brown@company.com",
            department="Engineering",
            status=ExpertStatus.OFFBOARDED,
            availability="offline",
            calendar_status="offline",
            slack_status="offline",
            expertise_areas=["Legacy API", "System Architecture"],
            endorsement_count=35,
            offboarded_date=datetime.now() - timedelta(days=60)
        ),
        Expert(
            id="expert_005",
            name="Lisa Wang",
            email="lisa.wang@company.com",
            department="Support",
            status=ExpertStatus.ACTIVE,
            availability="available",
            calendar_status="available",
            slack_status="active",
            expertise_areas=["AWS Billing", "Customer Support"],
            endorsement_count=12
        ),
        Expert(
            id="expert_006",
            name="David Kim",
            email="david.kim@company.com",
            department="Engineering",
            status=ExpertStatus.ACTIVE,
            availability="busy",
            calendar_status="busy",
            slack_status="active",
            expertise_areas=["Legacy API", "Backend Systems"],
            endorsement_count=18
        ),
    ]


def create_mock_interactions() -> list[KnowledgeInteraction]:
    """Create mock knowledge interactions."""
    now = datetime.now()
    
    return [
        # Recent AWS Billing solutions
        KnowledgeInteraction(
            id="int_001",
            expert_id="expert_001",
            topic="AWS Billing",
            content="Here's the fix for AWS billing issues: Check your reserved instances and make sure you're not paying for unused resources. Use Cost Explorer to identify anomalies.",
            interaction_type=InteractionType.SOLUTION,
            timestamp=now - timedelta(days=1),
            source="slack",
            thread_id="thread_aws_001",
            sentiment_score=0.8,
            outcome_score=0.9,
            linked_expert_ids=["expert_002"]
        ),
        KnowledgeInteraction(
            id="int_002",
            expert_id="expert_001",
            topic="AWS Billing",
            content="AWS Cost Optimization: Set up billing alerts at 80% threshold. Review monthly and cancel unused services.",
            interaction_type=InteractionType.DOCUMENTATION,
            timestamp=now - timedelta(days=5),
            source="slack",
            thread_id="thread_aws_002",
            sentiment_score=0.7,
            outcome_score=0.85
        ),
        KnowledgeInteraction(
            id="int_003",
            expert_id="expert_002",
            topic="AWS Billing",
            content="How do I fix unexpected AWS charges?",
            interaction_type=InteractionType.QUESTION,
            timestamp=now - timedelta(days=30),
            source="slack",
            thread_id="thread_aws_003",
            sentiment_score=-0.5,
            outcome_score=0.6,
            linked_expert_ids=["expert_001"]
        ),
        KnowledgeInteraction(
            id="int_004",
            expert_id="expert_002",
            topic="AWS Billing",
            content="Solution: Review CloudWatch metrics and identify resource spikes. Check for auto-scaling misconfigurations.",
            interaction_type=InteractionType.SOLUTION,
            timestamp=now - timedelta(days=90),
            source="jira",
            thread_id="jira_aws_001",
            sentiment_score=0.9,
            outcome_score=0.95
        ),
        KnowledgeInteraction(
            id="int_005",
            expert_id="expert_005",
            topic="AWS Billing",
            content="Customer reported billing issue. Escalated to engineering team.",
            interaction_type=InteractionType.DISCUSSION,
            timestamp=now - timedelta(days=7),
            source="slack",
            sentiment_score=0.0,
            outcome_score=0.5
        ),
        # Legacy API interactions (with offboarded expert)
        KnowledgeInteraction(
            id="int_006",
            expert_id="expert_004",
            topic="Legacy API",
            content="Legacy API architecture documentation: The system uses REST endpoints with authentication tokens. Rate limiting is 1000 req/min.",
            interaction_type=InteractionType.DOCUMENTATION,
            timestamp=now - timedelta(days=180),
            source="documentation",
            document_id="doc_legacy_001",
            sentiment_score=0.8,
            outcome_score=0.9
        ),
        KnowledgeInteraction(
            id="int_007",
            expert_id="expert_006",
            topic="Legacy API",
            content="Question about Legacy API authentication flow. How does token refresh work?",
            interaction_type=InteractionType.QUESTION,
            timestamp=now - timedelta(days=45),
            source="slack",
            thread_id="thread_legacy_001",
            sentiment_score=-0.3,
            outcome_score=0.4,
            linked_expert_ids=["expert_004"]
        ),
        KnowledgeInteraction(
            id="int_008",
            expert_id="expert_003",
            topic="Legacy API",
            content="Legacy API integration guide for Sales team: Use endpoint /api/v1/products with API key in header.",
            interaction_type=InteractionType.DOCUMENTATION,
            timestamp=now - timedelta(days=120),
            source="documentation",
            document_id="doc_legacy_002",
            sentiment_score=0.7,
            outcome_score=0.8
        ),
        KnowledgeInteraction(
            id="int_009",
            expert_id="expert_006",
            topic="Legacy API",
            content="Fixed the Legacy API rate limiting issue. Updated configuration to handle burst traffic.",
            interaction_type=InteractionType.SOLUTION,
            timestamp=now - timedelta(days=20),
            source="slack",
            thread_id="thread_legacy_002",
            sentiment_score=0.9,
            outcome_score=0.95,
            linked_expert_ids=["expert_004"]
        ),
        KnowledgeInteraction(
            id="int_010",
            expert_id="expert_004",
            topic="Legacy API",
            content="Legacy API maintenance procedures. Weekly backups and monthly security audits required.",
            interaction_type=InteractionType.DOCUMENTATION,
            timestamp=now - timedelta(days=200),
            source="documentation",
            document_id="doc_legacy_003",
            sentiment_score=0.8,
            outcome_score=0.85
        ),
    ]


def create_mock_endorsements() -> list[Endorsement]:
    """Create mock endorsements."""
    now = datetime.now()
    
    return [
        Endorsement(
            id="end_001",
            expert_id="expert_001",
            endorser_id="expert_002",
            topic="AWS Billing",
            timestamp=now - timedelta(days=10),
            verification_text="Yes, Sarah helped me fix AWS billing issues. Very knowledgeable!"
        ),
        Endorsement(
            id="end_002",
            expert_id="expert_001",
            endorser_id="expert_005",
            topic="AWS Billing",
            timestamp=now - timedelta(days=15),
            verification_text="Sarah is the go-to person for AWS billing questions."
        ),
        Endorsement(
            id="end_003",
            expert_id="expert_002",
            endorser_id="expert_001",
            topic="AWS Billing",
            timestamp=now - timedelta(days=20),
            verification_text="John helped me understand cost optimization strategies."
        ),
        Endorsement(
            id="end_004",
            expert_id="expert_006",
            endorser_id="expert_003",
            topic="Legacy API",
            timestamp=now - timedelta(days=25),
            verification_text="David knows the Legacy API inside and out."
        ),
    ]


def get_mock_knowledge_gaps() -> list:
    """Create mock knowledge gap alerts."""
    from utils.data_models import KnowledgeGap
    
    return [
        KnowledgeGap(
            topic="Legacy API",
            document_count=400,
            active_expert_count=1,
            risk_level="high",
            offboarded_expert_ids=["expert_004"],
            recommended_action="Train additional team members on Legacy API. Consider documentation review."
        ),
        KnowledgeGap(
            topic="Legacy Database System",
            document_count=250,
            active_expert_count=0,
            risk_level="critical",
            offboarded_expert_ids=["expert_007"],
            recommended_action="URGENT: No active experts available. Immediate knowledge transfer required."
        ),
    ]
