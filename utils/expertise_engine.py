"""
Expertise Scoring Engine for KnowledgeBridge.
Implements actionable recency, sentiment analysis, and endorsement loops.
"""

from typing import List, Dict, Optional
from datetime import datetime, timedelta
from utils.data_models import (
    Expert, KnowledgeInteraction, Endorsement, ExpertiseScore,
    InteractionType, ExpertStatus
)
import math


class ExpertiseScoringEngine:
    """Expertise scoring engine with advanced weighting."""
    
    def __init__(self):
        self.recency_decay_days = 365  # Weight decays over 1 year
        self.solution_weight = 2.0  # Solutions worth 2x questions
        self.endorsement_weight = 3.0  # Endorsements worth 3x regular interactions
    
    def calculate_expertise_score(
        self,
        expert_id: str,
        topic: str,
        interactions: List[KnowledgeInteraction],
        endorsements: List[Endorsement]
    ) -> ExpertiseScore:
        """
        Calculate comprehensive expertise score for an expert on a topic.
        
        Args:
            expert_id: Expert identifier
            topic: Topic/keyword
            interactions: List of interactions related to the topic
            endorsements: List of endorsements for this expert on this topic
        
        Returns:
            ExpertiseScore object with detailed scoring breakdown
        """
        # Filter interactions by topic (simple keyword match for demo)
        topic_interactions = [
            i for i in interactions
            if topic.lower() in i.topic.lower() or topic.lower() in i.content.lower()
        ]
        
        topic_endorsements = [
            e for e in endorsements
            if e.expert_id == expert_id and topic.lower() in e.topic.lower()
        ]
        
        if not topic_interactions and not topic_endorsements:
            return ExpertiseScore(
                expert_id=expert_id,
                topic=topic,
                score=0.0,
                recency_score=0.0,
                solution_score=0.0,
                endorsement_score=0.0,
                interaction_count=0
            )
        
        # Calculate recency score
        recency_score = self._calculate_recency_score(topic_interactions)
        
        # Calculate solution score (weight solutions higher than questions)
        solution_score = self._calculate_solution_score(topic_interactions)
        
        # Calculate endorsement score
        endorsement_score = self._calculate_endorsement_score(topic_endorsements)
        
        # Combine scores
        base_score = (recency_score * 0.4 + solution_score * 0.4 + 
                     (len(topic_interactions) / max(len(topic_interactions), 10)) * 0.2)
        
        # Apply endorsement multiplier
        endorsement_multiplier = 1.0 + (endorsement_score * self.endorsement_weight / 10)
        final_score = base_score * endorsement_multiplier
        
        # Get last interaction date
        last_interaction = max(
            [i.timestamp for i in topic_interactions],
            default=None
        )
        
        return ExpertiseScore(
            expert_id=expert_id,
            topic=topic,
            score=min(final_score, 100.0),  # Cap at 100
            recency_score=recency_score,
            solution_score=solution_score,
            endorsement_score=endorsement_score,
            interaction_count=len(topic_interactions),
            last_interaction_date=last_interaction
        )
    
    def _calculate_recency_score(self, interactions: List[KnowledgeInteraction]) -> float:
        """Calculate recency score (more recent = higher score)."""
        if not interactions:
            return 0.0
        
        now = datetime.now()
        scores = []
        
        for interaction in interactions:
            days_ago = (now - interaction.timestamp).days
            
            # Exponential decay: interactions from yesterday worth 1.0, 
            # interactions from 1 year ago worth ~0.37
            decay_factor = math.exp(-days_ago / self.recency_decay_days)
            scores.append(decay_factor)
        
        # Average the scores
        return sum(scores) / len(scores) * 100.0
    
    def _calculate_solution_score(self, interactions: List[KnowledgeInteraction]) -> float:
        """Calculate solution score (solutions weighted higher than questions)."""
        if not interactions:
            return 0.0
        
        total_score = 0.0
        
        for interaction in interactions:
            if interaction.interaction_type == InteractionType.SOLUTION:
                base_score = 1.0
            elif interaction.interaction_type == InteractionType.QUESTION:
                base_score = 0.3
            elif interaction.interaction_type == InteractionType.DOCUMENTATION:
                base_score = 0.8
            else:
                base_score = 0.5
            
            # Apply sentiment score if available
            if interaction.sentiment_score is not None:
                # Sentiment: negative = question, positive = solution
                sentiment_multiplier = (interaction.sentiment_score + 1) / 2
                base_score *= sentiment_multiplier
            
            # Apply outcome score if available
            if interaction.outcome_score is not None:
                base_score *= interaction.outcome_score
            
            total_score += base_score
        
        # Normalize to 0-100
        return (total_score / len(interactions)) * 100.0
    
    def _calculate_endorsement_score(self, endorsements: List[Endorsement]) -> float:
        """Calculate endorsement score."""
        if not endorsements:
            return 0.0
        
        # Recent endorsements worth more
        now = datetime.now()
        total_score = 0.0
        
        for endorsement in endorsements:
            days_ago = (now - endorsement.timestamp).days
            recency_factor = math.exp(-days_ago / 180)  # 6 month decay
            total_score += recency_factor
        
        # Normalize to 0-10 scale
        return min(total_score, 10.0)
    
    def find_experts_for_topic(
        self,
        topic: str,
        experts: List[Expert],
        interactions: List[KnowledgeInteraction],
        endorsements: List[Endorsement],
        limit: int = 10
    ) -> List[ExpertiseScore]:
        """
        Find and rank experts for a given topic.
        
        Returns:
            List of ExpertiseScore objects sorted by score (highest first)
        """
        scores = []
        
        for expert in experts:
            # Skip offboarded experts (they're handled separately via Ghost Knowledge Bridge)
            if expert.status == ExpertStatus.OFFBOARDED:
                continue
            
            score = self.calculate_expertise_score(
                expert.id,
                topic,
                interactions,
                endorsements
            )
            
            if score.score > 0:  # Only include experts with non-zero scores
                scores.append(score)
        
        # Sort by score descending
        scores.sort(key=lambda x: x.score, reverse=True)
        
        return scores[:limit]


def analyze_sentiment(text: str) -> Optional[float]:
    """
    Analyze sentiment of text to determine if it's a question or solution.
    
    Returns:
        Sentiment score from -1 (question) to 1 (solution)
    """
    # Simple heuristic-based sentiment analysis
    # In production, this would use an LLM or NLP library
    
    text_lower = text.lower()
    
    # Question indicators
    question_words = ['how', 'what', 'why', 'when', 'where', 'who', '?', 'help', 'problem', 'issue', 'error']
    question_score = sum(1 for word in question_words if word in text_lower)
    
    # Solution indicators
    solution_words = ['solution', 'fix', 'resolved', 'working', 'here is', 'try this', 'use', 'implement', 'done']
    solution_score = sum(1 for word in solution_words if word in text_lower)
    
    if question_score == 0 and solution_score == 0:
        return 0.0
    
    # Normalize to -1 to 1 range
    total = question_score + solution_score
    sentiment = (solution_score - question_score) / total
    
    return sentiment


def extract_solution_summary(expert_id: str, topic: str, interactions: List[KnowledgeInteraction]) -> List[str]:
    """
    Extract 3-bullet point summary of expert's past solutions.
    
    Returns:
        List of up to 3 summary points
    """
    # Filter to solution-type interactions
    solutions = [
        i for i in interactions
        if i.expert_id == expert_id and
        (i.interaction_type == InteractionType.SOLUTION or
         (i.sentiment_score is not None and i.sentiment_score > 0.3)) and
        (topic.lower() in i.topic.lower() or topic.lower() in i.content.lower())
    ]
    
    # Sort by recency and outcome score
    solutions.sort(key=lambda x: (
        x.outcome_score or 0,
        x.timestamp
    ), reverse=True)
    
    # Extract top 3 summaries
    summaries = []
    for solution in solutions[:3]:
        # Extract first sentence or first 100 chars
        content = solution.content
        if len(content) > 100:
            content = content[:100] + "..."
        
        summaries.append(content)
    
    return summaries
