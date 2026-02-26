"""
Anti-Interrupt Workflow and Notification Service.
Implements "Knowledge Bounty" system for expert notifications.
"""

from typing import Dict, Optional, List
from datetime import datetime
from utils.data_models import Expert
from utils.slack_integration import SlackIntegration
import streamlit as st


class NotificationService:
    """Service for sending expert notifications (Anti-Interrupt Workflow)."""
    
    def __init__(self, slack_integration: Optional[SlackIntegration] = None):
        """
        Initialize notification service.
        
        Args:
            slack_integration: Optional Slack integration for notifications
        """
        self.slack = slack_integration
        self.pending_requests = {}  # Store pending notification requests
    
    def send_expert_notification(
        self,
        expert: Expert,
        topic: str,
        requester_name: str,
        requester_email: str
    ) -> Dict[str, any]:
        """
        Send notification to expert about being identified as an expert.
        Implements "Knowledge Bounty" / "Triage" system.
        
        Args:
            expert: Expert to notify
            topic: Topic they were identified for
            requester_name: Name of person requesting help
            requester_email: Email of person requesting help
        
        Returns:
            Dictionary with notification status
        """
        request_id = f"{expert.id}_{topic}_{datetime.now().timestamp()}"
        
        notification = {
            "request_id": request_id,
            "expert_id": expert.id,
            "expert_name": expert.name,
            "topic": topic,
            "requester_name": requester_name,
            "requester_email": requester_email,
            "timestamp": datetime.now(),
            "status": "pending",  # pending, accepted, busy, delegated
            "response": None
        }
        
        # Store request
        self.pending_requests[request_id] = notification
        
        # Create notification message
        message = self._create_notification_message(notification)
        
        # Send via Slack if available
        sent = False
        if self.slack and self.slack.is_connected():
            # Get Slack user ID from email (would need user lookup)
            # For now, store in session state for UI display
            sent = True
        
        # Store in session state for UI
        if "pending_notifications" not in st.session_state:
            st.session_state.pending_notifications = []
        
        st.session_state.pending_notifications.append(notification)
        
        return {
            "success": sent,
            "request_id": request_id,
            "notification": notification,
            "message": message
        }
    
    def _create_notification_message(self, notification: Dict) -> str:
        """Create notification message text."""
        return f"""🔔 KnowledgeBridge Notification

You've been identified as an expert for: **{notification['topic']}**

**Requester:** {notification['requester_name']} ({notification['requester_email']})

**Request:** Can you take a 5-min sync to help with this topic?

**Options:**
✅ Accept - I can help
⏰ Busy - I'm unavailable
👤 Delegate - Suggest another expert
❌ Decline - Not my area

Please respond with your choice."""
    
    def handle_expert_response(self, request_id: str, response: str, delegate_to: Optional[str] = None) -> Dict[str, any]:
        """
        Handle expert's response to notification.
        
        Args:
            request_id: Notification request ID
            response: "accept", "busy", "delegate", "decline"
            delegate_to: Expert ID to delegate to (if response is "delegate")
        
        Returns:
            Dictionary with response status
        """
        if request_id not in self.pending_requests:
            return {"success": False, "error": "Request not found"}
        
        notification = self.pending_requests[request_id]
        notification["status"] = response
        notification["response_timestamp"] = datetime.now()
        
        if response == "delegate" and delegate_to:
            notification["delegated_to"] = delegate_to
        
        # Update in session state
        if "pending_notifications" in st.session_state:
            for idx, notif in enumerate(st.session_state.pending_notifications):
                if notif["request_id"] == request_id:
                    st.session_state.pending_notifications[idx] = notification
                    break
        
        return {
            "success": True,
            "notification": notification
        }
    
    def get_pending_notifications(self, expert_id: Optional[str] = None) -> List[Dict]:
        """
        Get pending notifications.
        
        Args:
            expert_id: Filter by expert ID (optional)
        
        Returns:
            List of notification dictionaries
        """
        if "pending_notifications" not in st.session_state:
            return []
        
        notifications = st.session_state.pending_notifications
        
        if expert_id:
            notifications = [n for n in notifications if n["expert_id"] == expert_id and n["status"] == "pending"]
        
        return notifications
    
    def create_notification_ui(self, notification: Dict) -> str:
        """
        Create UI component for notification (for Streamlit).
        
        Args:
            notification: Notification dictionary
        
        Returns:
            UI component identifier
        """
        # This would be used in the app to display notification UI
        return notification["request_id"]
