"""
Jira Integration for KnowledgeBridge.
Extracts knowledge from Jira tickets and issues.
"""

from typing import List, Dict, Optional
from datetime import datetime
import os

# Optional Jira import
try:
    from jira import JIRA
    JIRA_AVAILABLE = True
except ImportError:
    JIRA_AVAILABLE = False
    JIRA = None

from utils.data_models import KnowledgeInteraction, InteractionType, Expert


class JiraIntegration:
    """Jira integration for extracting knowledge interactions."""
    
    def __init__(self, server: Optional[str] = None, email: Optional[str] = None, api_token: Optional[str] = None):
        """
        Initialize Jira integration.
        
        Args:
            server: Jira server URL (e.g., https://yourcompany.atlassian.net)
            email: Jira user email
            api_token: Jira API token
        """
        self.server = server or os.getenv("JIRA_SERVER")
        self.email = email or os.getenv("JIRA_EMAIL")
        self.api_token = api_token or os.getenv("JIRA_API_TOKEN")
        
        if JIRA_AVAILABLE and self.server and self.email and self.api_token:
            try:
                self.client = JIRA(
                    server=self.server,
                    basic_auth=(self.email, self.api_token)
                )
            except Exception as e:
                print(f"Jira connection error: {e}")
                self.client = None
        else:
            self.client = None
    
    def is_connected(self) -> bool:
        """Check if Jira is connected."""
        return self.client is not None
    
    def test_connection(self) -> Dict[str, any]:
        """Test Jira connection."""
        if not self.client:
            return {"success": False, "error": "Jira credentials not configured"}
        
        try:
            user = self.client.current_user()
            return {
                "success": True,
                "user": user,
                "server": self.server
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def search_issues(self, jql: str, max_results: int = 100) -> List:
        """
        Search Jira issues using JQL.
        
        Args:
            jql: Jira Query Language query
            max_results: Maximum number of results
        
        Returns:
            List of Jira issue objects
        """
        if not self.client:
            return []
        
        try:
            issues = self.client.search_issues(jql, maxResults=max_results)
            return issues
        except Exception as e:
            print(f"Jira search error: {e}")
            return []
    
    def get_issue_comments(self, issue_key: str) -> List[Dict]:
        """
        Get comments from a Jira issue.
        
        Args:
            issue_key: Jira issue key (e.g., "PROJ-123")
        
        Returns:
            List of comment dictionaries
        """
        if not self.client:
            return []
        
        try:
            issue = self.client.issue(issue_key)
            comments = []
            for comment in issue.fields.comment.comments:
                comments.append({
                    "author": comment.author.displayName,
                    "author_email": comment.author.emailAddress,
                    "body": comment.body,
                    "created": comment.created,
                    "id": comment.id
                })
            return comments
        except Exception as e:
            print(f"Jira comments error: {e}")
            return []
    
    def extract_interactions_from_issues(
        self,
        issues: List,
        experts: List[Expert]
    ) -> List[KnowledgeInteraction]:
        """
        Extract KnowledgeInteraction objects from Jira issues.
        
        Args:
            issues: List of Jira issue objects
            experts: List of Expert objects to match users
        
        Returns:
            List of KnowledgeInteraction objects
        """
        interactions = []
        email_map = {expert.email.lower(): expert for expert in experts}
        
        for issue in issues:
            try:
                # Extract from issue description
                if issue.fields.description:
                    expert = email_map.get(issue.fields.reporter.emailAddress.lower()) if issue.fields.reporter else None
                    if expert:
                        interaction_type = InteractionType.DOCUMENTATION if issue.fields.issuetype.name == "Documentation" else InteractionType.SOLUTION
                        
                        interaction = KnowledgeInteraction(
                            id=f"jira_{issue.key}_desc",
                            expert_id=expert.id,
                            topic=self._extract_topic(issue.fields.summary or issue.fields.description),
                            content=issue.fields.description,
                            interaction_type=interaction_type,
                            timestamp=datetime.strptime(issue.fields.created[:19], "%Y-%m-%dT%H:%M:%S"),
                            source="jira",
                            document_id=issue.key,
                            sentiment_score=0.7 if interaction_type == InteractionType.SOLUTION else 0.0,
                            outcome_score=1.0 if issue.fields.resolution else 0.5
                        )
                        interactions.append(interaction)
                
                # Extract from comments
                comments = self.get_issue_comments(issue.key)
                for comment in comments:
                    expert = email_map.get(comment["author_email"].lower())
                    if expert:
                        interaction_type = InteractionType.SOLUTION if "solution" in comment["body"].lower() or "fix" in comment["body"].lower() else InteractionType.DISCUSSION
                        
                        interaction = KnowledgeInteraction(
                            id=f"jira_{issue.key}_comment_{comment['id']}",
                            expert_id=expert.id,
                            topic=self._extract_topic(issue.fields.summary or comment["body"]),
                            content=comment["body"],
                            interaction_type=interaction_type,
                            timestamp=datetime.strptime(comment["created"][:19], "%Y-%m-%dT%H:%M:%S"),
                            source="jira",
                            document_id=issue.key,
                            thread_id=f"issue_{issue.key}",
                            sentiment_score=0.7 if interaction_type == InteractionType.SOLUTION else 0.0,
                            outcome_score=0.8
                        )
                        interactions.append(interaction)
            
            except Exception as e:
                print(f"Error processing issue {issue.key}: {e}")
                continue
        
        return interactions
    
    def _extract_topic(self, text: str) -> str:
        """Extract topic from text."""
        if not text:
            return "General"
        
        topics = ["AWS", "billing", "API", "database", "cloud", "infrastructure",
                 "legacy", "cost", "optimization", "security", "devops"]
        
        text_lower = text.lower()
        for topic in topics:
            if topic.lower() in text_lower:
                return topic.title()
        
        return "General"
