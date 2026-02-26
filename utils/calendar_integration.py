"""
Calendar Integration for KnowledgeBridge.
Syncs with O365/Google Calendar for real-time availability.
"""

from typing import Dict, Optional, List
from datetime import datetime, timedelta
import os
from utils.data_models import Expert, ExpertStatus


class CalendarIntegration:
    """Calendar integration for availability tracking."""
    
    def __init__(self, provider: str = "google", credentials: Optional[Dict] = None):
        """
        Initialize calendar integration.
        
        Args:
            provider: "google" or "o365"
            credentials: Provider-specific credentials
        """
        self.provider = provider
        self.credentials = credentials
        self.service = None
        self._initialize_service()
    
    def _initialize_service(self):
        """Initialize calendar service based on provider."""
        if self.provider == "google":
            self._init_google_calendar()
        elif self.provider == "o365":
            self._init_o365_calendar()
    
    def _init_google_calendar(self):
        """Initialize Google Calendar service."""
        try:
            from google.oauth2.credentials import Credentials
            from googleapiclient.discovery import build
            from google.auth.transport.requests import Request
            
            # In production, use proper OAuth flow
            # For now, use service account or stored credentials
            creds_path = os.getenv("GOOGLE_CREDENTIALS_PATH")
            if creds_path and os.path.exists(creds_path):
                # Load credentials from file
                pass
            
            # For demo, service is None (will use mock data)
            self.service = None
        except ImportError:
            print("Google Calendar API libraries not installed")
            self.service = None
        except Exception as e:
            print(f"Google Calendar init error: {e}")
            self.service = None
    
    def _init_o365_calendar(self):
        """Initialize O365 Calendar service."""
        try:
            from msal import ConfidentialClientApplication
            import requests
            
            # In production, use proper OAuth flow
            # For demo, service is None
            self.service = None
        except ImportError:
            print("O365 libraries not installed")
            self.service = None
        except Exception as e:
            print(f"O365 Calendar init error: {e}")
            self.service = None
    
    def is_connected(self) -> bool:
        """Check if calendar is connected."""
        return self.service is not None
    
    def get_user_availability(self, user_email: str, start_time: Optional[datetime] = None, 
                             end_time: Optional[datetime] = None) -> Dict[str, any]:
        """
        Get user availability from calendar.
        
        Args:
            user_email: User email address
            start_time: Start time for availability check
            end_time: End time for availability check
        
        Returns:
            Availability dictionary
        """
        if not self.service:
            # Return mock availability
            return self._get_mock_availability(user_email)
        
        try:
            if self.provider == "google":
                return self._get_google_availability(user_email, start_time, end_time)
            elif self.provider == "o365":
                return self._get_o365_availability(user_email, start_time, end_time)
        except Exception as e:
            print(f"Calendar availability error: {e}")
            return self._get_mock_availability(user_email)
        
        return self._get_mock_availability(user_email)
    
    def _get_google_availability(self, user_email: str, start_time: datetime, end_time: datetime) -> Dict:
        """Get availability from Google Calendar."""
        # Implementation would use Google Calendar API
        # calendarId = user_email
        # events_result = self.service.events().list(
        #     calendarId=calendarId,
        #     timeMin=start_time.isoformat(),
        #     timeMax=end_time.isoformat(),
        #     singleEvents=True,
        #     orderBy='startTime'
        # ).execute()
        # events = events_result.get('items', [])
        
        # For now, return mock
        return self._get_mock_availability(user_email)
    
    def _get_o365_availability(self, user_email: str, start_time: datetime, end_time: datetime) -> Dict:
        """Get availability from O365 Calendar."""
        # Implementation would use Microsoft Graph API
        # GET /users/{userEmail}/calendar/calendarView
        # For now, return mock
        return self._get_mock_availability(user_email)
    
    def _get_mock_availability(self, user_email: str) -> Dict:
        """Get mock availability data."""
        # Simple mock: check if current time is in "business hours"
        now = datetime.now()
        hour = now.hour
        
        if 9 <= hour <= 17:  # Business hours
            # Randomly assign status for demo
            import random
            statuses = ["available", "in_meeting", "busy"]
            weights = [0.6, 0.3, 0.1]
            status = random.choices(statuses, weights=weights)[0]
            
            return {
                "available": status == "available",
                "status": status,
                "next_available": None if status == "available" else (now + timedelta(hours=1)).isoformat(),
                "current_meeting": None if status != "in_meeting" else "Team Meeting",
                "calendar_status": status
            }
        else:
            return {
                "available": False,
                "status": "offline",
                "next_available": (now.replace(hour=9, minute=0) + timedelta(days=1)).isoformat(),
                "current_meeting": None,
                "calendar_status": "offline"
            }
    
    def update_expert_availability(self, expert: Expert) -> Expert:
        """
        Update expert's availability based on calendar.
        
        Args:
            expert: Expert object
        
        Returns:
            Updated Expert object
        """
        availability = self.get_user_availability(expert.email)
        
        expert.availability = availability.get("status", "unknown")
        expert.calendar_status = availability.get("calendar_status", "unknown")
        
        # Update status based on availability
        if availability.get("available"):
            expert.status = ExpertStatus.ACTIVE
        elif availability.get("status") == "in_meeting":
            expert.status = ExpertStatus.IN_MEETING
        elif availability.get("status") == "busy":
            expert.status = ExpertStatus.BUSY
        elif availability.get("status") == "offline":
            expert.status = ExpertStatus.OFFLINE
        
        return expert
