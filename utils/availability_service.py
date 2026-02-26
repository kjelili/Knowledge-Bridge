"""
Expert Availability Service - Integration with calendars and Slack status.
"""

from typing import Dict, Optional
from utils.data_models import Expert, ExpertStatus


def get_expert_availability_status(expert: Expert) -> Dict[str, str]:
    """
    Get comprehensive availability status for an expert.
    
    Returns:
        Dictionary with availability information
    """
    status_info = {
        "status": expert.status.value,
        "availability": expert.availability or "unknown",
        "calendar_status": expert.calendar_status or "unknown",
        "slack_status": expert.slack_status or "unknown",
        "is_available": False,
        "recommended_action": ""
    }
    
    # Determine if expert is available
    if expert.status == ExpertStatus.ACTIVE:
        if expert.availability == "available" and expert.calendar_status == "available":
            status_info["is_available"] = True
            status_info["recommended_action"] = "Available - Good to contact"
        elif expert.availability == "in_meeting" or expert.calendar_status == "busy":
            status_info["is_available"] = False
            status_info["recommended_action"] = "Currently in a meeting - Consider alternative expert"
        elif expert.slack_status == "active":
            status_info["is_available"] = True
            status_info["recommended_action"] = "Active on Slack - Available for quick questions"
        else:
            status_info["is_available"] = False
            status_info["recommended_action"] = "Status unclear - May be busy"
    elif expert.status == ExpertStatus.OFFBOARDED:
        status_info["is_available"] = False
        status_info["recommended_action"] = "Expert has left the company"
    else:
        status_info["is_available"] = False
        status_info["recommended_action"] = f"Status: {expert.status.value}"
    
    return status_info


def format_availability_message(expert: Expert) -> str:
    """Format a human-readable availability message."""
    status_info = get_expert_availability_status(expert)
    
    if status_info["is_available"]:
        return f"✅ {expert.name} is available ({status_info['slack_status']} on Slack)"
    elif expert.status == ExpertStatus.IN_MEETING:
        return f"⏰ {expert.name} is in a meeting"
    elif expert.status == ExpertStatus.BUSY:
        return f"🔴 {expert.name} is busy"
    elif expert.status == ExpertStatus.OFFBOARDED:
        return f"👻 {expert.name} has left the company"
    else:
        return f"⚪ {expert.name} status: {expert.status.value}"


def get_availability_priority_score(expert: Expert) -> float:
    """
    Get a priority score based on availability (higher = more available).
    
    Returns:
        Score from 0 to 1
    """
    if expert.status == ExpertStatus.OFFBOARDED:
        return 0.0
    
    score = 0.5  # Base score
    
    if expert.availability == "available":
        score += 0.3
    elif expert.availability == "in_meeting":
        score -= 0.2
    elif expert.availability == "busy":
        score -= 0.3
    
    if expert.calendar_status == "available":
        score += 0.2
    elif expert.calendar_status == "busy":
        score -= 0.2
    
    if expert.slack_status == "active":
        score += 0.1
    
    return max(0.0, min(1.0, score))
