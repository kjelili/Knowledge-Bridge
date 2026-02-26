# Optional Dependencies Guide

KnowledgeBridge is designed to work with or without optional integration dependencies. This guide explains what happens when dependencies are missing.

## Core Functionality (Always Works)

The following features work without any additional dependencies:
- ✅ Expert search and ranking
- ✅ Expertise scoring engine
- ✅ Ghost Knowledge Bridge
- ✅ Knowledge gap detection
- ✅ Expert profiles
- ✅ Basic availability tracking (mock data)

## Optional Dependencies

### Slack Integration (`slack-sdk`)

**Install:** `pip install slack-sdk`

**What it adds:**
- Extract knowledge from Slack conversations
- Get user status from Slack
- Send notifications via Slack
- Real-time Slack integration

**Without it:**
- Slack integration tab shows warning
- Mock data used for demonstrations
- App continues to work normally

### Jira Integration (`jira`)

**Install:** `pip install jira`

**What it adds:**
- Extract solutions from Jira tickets
- Track issue resolutions
- Convert Jira data to knowledge interactions

**Without it:**
- Jira integration tab shows warning
- Mock data used for demonstrations
- App continues to work normally

### LLM Integration (`openai`)

**Install:** `pip install openai`

**What it adds:**
- Advanced sentiment analysis using GPT models
- LLM-powered solution summaries
- Enhanced question/solution classification

**Without it:**
- Falls back to simple sentiment analysis
- Basic solution summaries (not LLM-enhanced)
- App continues to work normally

### Graph Visualization (`networkx`, `plotly`)

**Install:** `pip install networkx plotly`

**What it adds:**
- Interactive knowledge flow graphs
- Visual representation of expert relationships
- Department flow analysis
- Graph-based analytics

**Without it:**
- Knowledge Graph tab shows warning
- Graph visualization unavailable
- Other features continue to work

### Calendar Integration

**For Google Calendar:**
- `pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib`

**For O365 Calendar:**
- `pip install msal`

**What it adds:**
- Real-time availability from calendars
- Meeting detection
- Busy status tracking

**Without it:**
- Uses mock availability data
- Basic availability tracking still works
- App continues to work normally

## Installation Options

### Minimal Installation (Core Features Only)

```bash
pip install streamlit pandas python-dotenv
```

### Full Installation (All Features)

```bash
pip install -r requirements.txt
```

### Selective Installation

Install only what you need:

```bash
# Core
pip install streamlit pandas python-dotenv

# Slack integration
pip install slack-sdk

# Jira integration
pip install jira

# LLM integration
pip install openai

# Graph visualization
pip install networkx plotly

# Calendar integration (choose one)
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib  # Google
pip install msal  # O365
```

## How It Works

The application uses try/except blocks to gracefully handle missing dependencies:

1. **Optional Imports:** Integration modules try to import dependencies
2. **Availability Flags:** Each module sets a flag (e.g., `SLACK_SDK_AVAILABLE`)
3. **Graceful Degradation:** If dependencies are missing, features use fallbacks
4. **User Notifications:** UI shows warnings when features are unavailable
5. **Fallback Data:** Mock data and simple algorithms used when advanced features unavailable

## Error Messages

If you see warnings like:
- "Slack integration not available. Install slack-sdk: pip install slack-sdk"
- "NetworkX and Plotly are required for graph visualization"

These are informational - the app will continue to work. Install the dependencies to enable those features.

## Recommendation

For development and testing:
- Start with minimal installation
- Add integrations as needed
- Install all dependencies for full feature set

For production:
- Install all dependencies for best experience
- Configure integrations as needed
- Use environment variables for API keys

---

**The app is designed to work at any level of dependency installation!** 🎉
