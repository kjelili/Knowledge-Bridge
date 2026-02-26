"""
Slack Integration for KnowledgeBridge.
Extracts knowledge from Slack conversations and threads.
"""

from typing import List, Dict, Optional
from datetime import datetime
import os

# Optional Slack SDK import
try:
    from slack_sdk import WebClient
    from slack_sdk.errors import SlackApiError
    SLACK_SDK_AVAILABLE = True
except ImportError:
    SLACK_SDK_AVAILABLE = False
    WebClient = None
    SlackApiError = Exception

from utils.data_models import KnowledgeInteraction, InteractionType, Expert
from utils.expertise_engine import analyze_sentiment


class SlackIntegration:
    """Slack integration for extracting knowledge interactions."""
    
    def __init__(self, token: Optional[str] = None):
        """
        Initialize Slack integration.
        
        Args:
            token: Slack bot token or user token
        """
        self.token = token or os.getenv("SLACK_BOT_TOKEN")
        if SLACK_SDK_AVAILABLE and self.token:
            self.client = WebClient(token=self.token)
        else:
            self.client = None
    
    def is_connected(self) -> bool:
        """Check if Slack is connected."""
        return self.client is not None
    
    def test_connection(self) -> Dict[str, any]:
        """Test Slack connection."""
        if not self.client:
            return {"success": False, "error": "No Slack token configured"}
        
        try:
            response = self.client.auth_test()
            return {
                "success": True,
                "user_id": response["user_id"],
                "team": response["team"],
                "user": response.get("user", "unknown")
            }
        except SlackApiError as e:
            return {"success": False, "error": str(e)}
    
    def search_conversations(self, query: str, max_results: int = 100) -> List[Dict]:
        """
        Search Slack conversations for a query.
        
        Args:
            query: Search query
            max_results: Maximum number of results
        
        Returns:
            List of conversation dictionaries
        """
        if not self.client:
            return []
        
        try:
            response = self.client.search_messages(query=query, count=max_results)
            messages = response.get("messages", {}).get("matches", [])
            return messages
        except SlackApiError as e:
            print(f"Slack search error: {e}")
            return []
    
    def get_channel_messages(self, channel_id: str, limit: int = 100) -> List[Dict]:
        """
        Get messages from a Slack channel.
        
        Args:
            channel_id: Slack channel ID
            limit: Maximum number of messages
        
        Returns:
            List of message dictionaries
        """
        if not self.client:
            return []
        
        try:
            response = self.client.conversations_history(
                channel=channel_id,
                limit=limit
            )
            return response.get("messages", [])
        except SlackApiError as e:
            print(f"Slack channel error: {e}")
            return []
    
    def get_thread_replies(self, channel_id: str, ts: str) -> List[Dict]:
        """
        Get thread replies for a message.
        
        Args:
            channel_id: Slack channel ID
            ts: Message timestamp
        
        Returns:
            List of reply dictionaries
        """
        if not self.client:
            return []
        
        try:
            response = self.client.conversations_replies(
                channel=channel_id,
                ts=ts
            )
            return response.get("messages", [])
        except SlackApiError as e:
            print(f"Slack thread error: {e}")
            return []
    
    def get_user_status(self, user_id: str) -> Dict[str, any]:
        """
        Get user status (active, away, etc.).
        
        Args:
            user_id: Slack user ID
        
        Returns:
            User status dictionary
        """
        if not self.client:
            return {"status": "unknown", "presence": "unknown"}
        
        try:
            presence = self.client.users_getPresence(user=user_id)
            return {
                "status": presence.get("status", "unknown"),
                "presence": presence.get("presence", "unknown"),
                "online": presence.get("presence") == "active"
            }
        except SlackApiError as e:
            return {"status": "unknown", "presence": "unknown", "error": str(e)}
    
    def extract_interactions_from_messages(
        self,
        messages: List[Dict],
        experts: List[Expert]
    ) -> List[KnowledgeInteraction]:
        """
        Extract KnowledgeInteraction objects from Slack messages.
        
        Args:
            messages: List of Slack message dictionaries
            experts: List of Expert objects to match users
        
        Returns:
            List of KnowledgeInteraction objects
        """
        interactions = []
        user_map = {expert.email.split("@")[0]: expert for expert in experts}
        
        for msg in messages:
            user_id = msg.get("user", "")
            text = msg.get("text", "")
            ts = msg.get("ts", "")
            channel = msg.get("channel", {}).get("id", "") if isinstance(msg.get("channel"), dict) else msg.get("channel", "")
            thread_ts = msg.get("thread_ts") or msg.get("ts")
            
            if not text or not user_id:
                continue
            
            # Try to find expert by user ID or email prefix
            expert = None
            user_info = self._get_user_info(user_id) if self.client else {}
            user_email = user_info.get("profile", {}).get("email", "")
            
            if user_email:
                for expert_obj in experts:
                    if expert_obj.email.lower() == user_email.lower():
                        expert = expert_obj
                        break
            
            if not expert:
                continue
            
            # Determine interaction type
            interaction_type = InteractionType.DISCUSSION
            if "?" in text or text.lower().startswith(("how", "what", "why", "when", "where", "who")):
                interaction_type = InteractionType.QUESTION
            elif any(word in text.lower() for word in ["solution", "fix", "here is", "try this", "use", "implement"]):
                interaction_type = InteractionType.SOLUTION
            
            # Analyze sentiment
            sentiment_score = analyze_sentiment(text)
            
            # Extract topic (simple keyword extraction)
            topic = self._extract_topic(text)
            
            interaction = KnowledgeInteraction(
                id=f"slack_{ts}",
                expert_id=expert.id,
                topic=topic,
                content=text,
                interaction_type=interaction_type,
                timestamp=datetime.fromtimestamp(float(ts)),
                source="slack",
                thread_id=f"thread_{thread_ts}",
                sentiment_score=sentiment_score,
                outcome_score=0.7 if interaction_type == InteractionType.SOLUTION else 0.5
            )
            
            interactions.append(interaction)
        
        return interactions
    
    def _get_user_info(self, user_id: str) -> Dict:
        """Get user information from Slack."""
        if not self.client:
            return {}
        
        try:
            response = self.client.users_info(user=user_id)
            return response.get("user", {})
        except SlackApiError:
            return {}
    
    def _extract_topic(self, text: str) -> str:
        """Extract topic/keyword from text (simple implementation)."""
        # Common tech topics
        topics = ["AWS", "billing", "API", "database", "cloud", "infrastructure", 
                 "legacy", "cost", "optimization", "security", "devops"]
        
        text_lower = text.lower()
        for topic in topics:
            if topic.lower() in text_lower:
                return topic.title()
        
        return "General"
    
    def send_notification(self, user_id: str, message: str) -> bool:
        """
        Send a notification/DM to a Slack user.
        
        Args:
            user_id: Slack user ID
            message: Message to send
        
        Returns:
            True if successful
        """
        if not self.client:
            return False
        
        try:
            self.client.chat_postMessage(
                channel=user_id,
                text=message
            )
            return True
        except SlackApiError as e:
            print(f"Slack notification error: {e}")
            return False
