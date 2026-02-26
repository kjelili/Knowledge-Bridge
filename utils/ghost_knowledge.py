"""
Ghost Knowledge Bridge - Finding replacements for offboarded experts.
"""

from typing import List, Dict, Optional, Tuple
from utils.data_models import Expert, KnowledgeInteraction, ExpertStatus, ExpertiseScore
from collections import defaultdict


def find_closest_apprentice(
    offboarded_expert: Expert,
    active_experts: List[Expert],
    interactions: List[KnowledgeInteraction]
) -> Optional[Tuple[Expert, float]]:
    """
    Find the "closest apprentice" - the person who interacted most with 
    the offboarded expert's documentation or threads.
    
    Args:
        offboarded_expert: The offboarded expert
        active_experts: List of active experts
        interactions: All knowledge interactions
    
    Returns:
        Tuple of (apprentice Expert, interaction_score) or None
    """
    if offboarded_expert.status != ExpertStatus.OFFBOARDED:
        return None
    
    # Find interactions involving the offboarded expert
    expert_interactions = [
        i for i in interactions
        if i.expert_id == offboarded_expert.id
    ]
    
    if not expert_interactions:
        return None
    
    # Get thread IDs and document IDs from offboarded expert's interactions
    thread_ids = {i.thread_id for i in expert_interactions if i.thread_id}
    document_ids = {i.document_id for i in expert_interactions if i.document_id}
    
    # Count interactions by active experts with these threads/documents
    expert_interaction_counts = defaultdict(int)
    
    for interaction in interactions:
        # Skip the offboarded expert themselves
        if interaction.expert_id == offboarded_expert.id:
            continue
        
        # Check if this interaction is related to offboarded expert's work
        is_related = False
        
        if interaction.thread_id and interaction.thread_id in thread_ids:
            is_related = True
        elif interaction.document_id and interaction.document_id in document_ids:
            is_related = True
        elif interaction.linked_expert_ids and offboarded_expert.id in interaction.linked_expert_ids:
            is_related = True
        
        if is_related:
            expert_interaction_counts[interaction.expert_id] += 1
    
    if not expert_interaction_counts:
        return None
    
    # Find expert with highest interaction count
    best_expert_id = max(expert_interaction_counts.items(), key=lambda x: x[1])[0]
    best_score = expert_interaction_counts[best_expert_id]
    
    # Find the expert object
    for expert in active_experts:
        if expert.id == best_expert_id:
            return (expert, float(best_score))
    
    return None


def apply_ghost_knowledge_bridge(
    topic: str,
    experts: List[Expert],
    interactions: List[KnowledgeInteraction],
    expertise_scores: List
) -> List:
    """
    Apply Ghost Knowledge Bridge: if top expert is offboarded, 
    replace with their closest apprentice.
    
    Args:
        topic: Search topic
        experts: All experts
        interactions: All interactions
        expertise_scores: List of expertise scores (will be modified)
    
    Returns:
        Modified expertise_scores with apprentices inserted
    """
    if not expertise_scores:
        return expertise_scores
    
    # Check if top expert is offboarded
    top_expert_id = expertise_scores[0].expert_id
    top_expert = next((e for e in experts if e.id == top_expert_id), None)
    
    if not top_expert or top_expert.status != ExpertStatus.OFFBOARDED:
        return expertise_scores
    
    # Find closest apprentice
    active_experts = [e for e in experts if e.status != ExpertStatus.OFFBOARDED]
    apprentice_result = find_closest_apprentice(top_expert, active_experts, interactions)
    
    if apprentice_result:
        apprentice, interaction_score = apprentice_result
        
        # Create a modified expertise score for the apprentice
        # Use the offboarded expert's score as base, adjusted by interaction score
        base_score = expertise_scores[0]
        apprentice_score = ExpertiseScore(
            expert_id=apprentice.id,
            topic=topic,
            score=base_score.score * 0.8,  # Slightly lower than original expert
            recency_score=base_score.recency_score,
            solution_score=base_score.solution_score,
            endorsement_score=base_score.endorsement_score,
            interaction_count=int(base_score.interaction_count * 0.7),
            last_interaction_date=base_score.last_interaction_date
        )
        
        # Insert apprentice at the top (or near top)
        # Remove the offboarded expert from the list
        filtered_scores = [s for s in expertise_scores if s.expert_id != top_expert_id]
        
        # Insert apprentice at appropriate position based on score
        inserted = False
        for i, score in enumerate(filtered_scores):
            if apprentice_score.score >= score.score:
                filtered_scores.insert(i, apprentice_score)
                inserted = True
                break
        
        if not inserted:
            filtered_scores.append(apprentice_score)
        
        return filtered_scores
    
    # If no apprentice found, just remove offboarded expert
    return [s for s in expertise_scores if s.expert_id != top_expert_id]
