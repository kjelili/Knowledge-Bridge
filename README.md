# KnowledgeBridge 🌉

An expertise discovery and knowledge management system that helps organizations find the right experts using advanced scoring algorithms, availability tracking, and proactive knowledge gap identification.

## Features

- 🔍 **Expert Search**: Find experts on any topic using advanced expertise scoring
- 📊 **Expertise Scoring Engine**: 
  - Actionable Recency: Recent solutions weighted higher than old ones
  - **LLM-Powered Sentiment Analysis**: Advanced OpenAI integration to distinguish questions from solutions
  - Endorsement Loops: Peer verification system
- 👻 **Ghost Knowledge Bridge**: Automatically finds "closest apprentices" when experts leave the company
- 📅 **Expert Availability Pulse**: Real-time availability tracking with calendar and Slack status integration
- 📈 **Knowledge Gap Detection**: Proactive alerts for knowledge silos and risks
- 💡 **Solution Summaries**: Get 3-bullet point summaries (LLM-enhanced) of each expert's past solutions
- 📊 **Knowledge Flow Graph**: Interactive visualization of how knowledge flows between departments and experts
- 🔔 **Anti-Interrupt Workflow**: "Knowledge Bounty" system with expert notifications and triage workflow
- 🔌 **Full Integrations**: 
  - **Slack**: Extract knowledge from conversations and threads
  - **Jira**: Track solutions from tickets and issues
  - **Calendar**: Real-time availability sync (Google Calendar / O365)
  - **OpenAI**: Advanced LLM integration for sentiment analysis and summarization

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd "Knowledge Bridge"
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`.

## Usage

### Finding Experts

1. Go to the **Find Expert** tab
2. Enter a topic or keyword (e.g., "AWS Billing", "Legacy API")
3. View ranked experts with:
   - Expertise scores (0-100)
   - Availability status
   - Past solution summaries
   - Endorsement counts
   - Score breakdowns

### Knowledge Gaps

1. Go to the **Knowledge Gaps** tab
2. View proactive alerts for:
   - Topics with too few active experts
   - Knowledge silos (offboarded experts)
   - Risk levels (low, medium, high, critical)
   - Recommended actions

### Knowledge Flow Graph

1. Go to the **Knowledge Graph** tab
2. View interactive graph visualization
3. See knowledge flow between departments
4. Identify bottlenecks and knowledge sources/sinks

### Notifications (Anti-Interrupt Workflow)

1. Go to the **Notifications** tab
2. View pending expert notifications
3. Handle requests: Accept, Busy, Delegate, or Decline
4. Manage "Knowledge Bounty" requests

### Integrations

1. Go to the **Integrations** tab
2. Configure Slack, Jira, Calendar, and OpenAI integrations
3. Test connection status
4. View integration health

### Expert Profiles

1. Go to the **Expert Profiles** tab
2. Browse all experts
3. Filter by department or status
4. View detailed profiles and expertise areas

## Key Concepts

### Expertise Scoring

KnowledgeBridge uses a sophisticated scoring algorithm that weighs:

1. **Recency**: More recent interactions are weighted higher (exponential decay over 1 year)
2. **Solution Quality**: Solutions and documentation are weighted higher than questions
3. **Endorsements**: Peer verifications boost expert scores
4. **Interaction Count**: Volume of relevant interactions

### Ghost Knowledge Bridge

When an expert leaves the company, KnowledgeBridge automatically:
- Identifies their "closest apprentice" - the person who interacted most with their documentation/threads
- Recommends the apprentice as a replacement
- Maintains knowledge continuity

### Availability Tracking

Experts are ranked not just by expertise, but also by availability:
- Calendar status (O365/Google Calendar integration ready)
- Slack status (active, away, offline)
- Meeting status
- Priority scoring for contact recommendations

## Project Structure

```
Knowledge Bridge/
├── app.py                      # Main Streamlit application
├── utils/                      # Utility modules
│   ├── __init__.py
│   ├── data_models.py         # Data models (Expert, Interaction, etc.)
│   ├── expertise_engine.py    # Expertise scoring algorithms
│   ├── ghost_knowledge.py     # Ghost Knowledge Bridge logic
│   ├── availability_service.py # Availability tracking
│   └── mock_data.py           # Mock data for demonstration
├── .streamlit/                 # Streamlit configuration
│   ├── config.toml            # Streamlit configuration
│   └── secrets.toml.example   # Secrets template
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Docker configuration
├── README.md                   # This file
├── BUILD_STRATEGY.md          # Build and deployment strategy
├── REQUIREMENTS_DOC.md        # Detailed requirements from KnowledgeB.docx
└── QUICKSTART.md              # Quick start guide
```

## Build Strategy (Phases)

### Phase 1: The Mapper ✅ COMPLETE
- Build connectors and expertise-scoring algorithm
- Expert search and ranking
- Basic availability tracking
- Ghost Knowledge Bridge

### Phase 2: The Graph ✅ COMPLETE
- Visualize knowledge flows between departments
- Identify knowledge bottlenecks
- Department-level analytics
- Interactive graph visualization with NetworkX/Plotly

### Phase 3: The Synthesis ✅ COMPLETE
- 3-bullet point solution summaries (LLM-enhanced)
- Expert recommendation details
- Knowledge gap recommendations

### Enhanced Features ✅ COMPLETE
- Full Slack/Jira integration
- Calendar sync for availability (Google/O365)
- Knowledge flow graph visualization
- Anti-interrupt workflow with notifications
- Advanced LLM integration for sentiment analysis

## Integrations

KnowledgeBridge includes full integrations:

- **✅ Slack**: Extract knowledge from conversations and threads, get user status
- **✅ Jira**: Track solutions and documentation from tickets and issues
- **✅ O365/Google Calendar**: Real-time availability tracking and sync
- **✅ OpenAI**: Advanced LLM integration for sentiment analysis and solution summarization

### Configuration

Set environment variables or configure in the Integrations tab:
- `SLACK_BOT_TOKEN`: Slack bot token
- `JIRA_SERVER`: Jira server URL
- `JIRA_EMAIL`: Jira user email
- `JIRA_API_TOKEN`: Jira API token
- `OPENAI_API_KEY`: OpenAI API key
- `GOOGLE_CREDENTIALS_PATH`: Path to Google Calendar credentials (optional)

## Deployment

### Streamlit Community Cloud

1. Push your code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Sign in with GitHub
4. Click "New app"
5. Select your repository and branch
6. Set the main file path to `app.py`
7. Deploy!

See [BUILD_STRATEGY.md](BUILD_STRATEGY.md) for detailed deployment instructions for other platforms.

## Configuration

### Streamlit Configuration

Configuration is managed in `.streamlit/config.toml`:

```toml
[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"
```

## Data Models

- **Expert**: Employee/expert information with status and availability
- **KnowledgeInteraction**: Interactions with knowledge (questions, solutions, documentation)
- **Endorsement**: Peer verifications of expertise
- **ExpertiseScore**: Calculated expertise scores with breakdowns
- **KnowledgeGap**: Knowledge silo and risk alerts

## Troubleshooting

### Common Issues

1. **No Experts Found**
   - Check if mock data is loaded
   - Verify search query matches available topics

2. **Score Calculation Issues**
   - Ensure interactions and endorsements are properly formatted
   - Check date/timestamp formats

3. **Import Errors**
   - Verify all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version (3.8+)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
- Check [REQUIREMENTS_DOC.md](REQUIREMENTS_DOC.md) for detailed requirements
- Review [BUILD_STRATEGY.md](BUILD_STRATEGY.md) for deployment guidance
- See [QUICKSTART.md](QUICKSTART.md) for quick start instructions

## Changelog

### Version 2.0.0 (Enhanced with All Integrations) ✅
- Full Slack integration for knowledge extraction
- Full Jira integration for ticket-based solutions
- Calendar sync (Google Calendar / O365) for real-time availability
- Knowledge flow graph visualization (NetworkX/Plotly)
- Anti-interrupt workflow with notification system
- Advanced LLM integration (OpenAI) for sentiment analysis
- LLM-enhanced solution summaries
- Integration configuration UI
- Notification management interface

### Version 1.0.0 (Phase 1 Complete)
- Initial release
- Expertise scoring engine
- Ghost Knowledge Bridge
- Availability tracking
- Knowledge gap detection
- Solution summaries
- Expert search and ranking

---

**Built for enterprise knowledge management** 🌉
