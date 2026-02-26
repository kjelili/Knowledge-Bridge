# Quick Start Guide - KnowledgeBridge

Get up and running with KnowledgeBridge in minutes!

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

## Installation

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Run the Application

```bash
streamlit run app.py
```

The application will automatically open in your default web browser at `http://localhost:8501`.

## Using the Application

### Find an Expert

1. Go to the **Find Expert** tab
2. Enter a topic or keyword (e.g., "AWS Billing", "Legacy API")
3. Click **Find Experts** or use one of the example topics
4. View ranked experts with:
   - Expertise scores (0-100)
   - Availability status (available, in meeting, busy)
   - Past solution summaries (3-bullet points)
   - Score breakdowns (recency, solution quality, endorsements)

### View Knowledge Gaps

1. Go to the **Knowledge Gaps** tab
2. See proactive alerts for:
   - Topics with too few active experts
   - Knowledge silos (offboarded experts)
   - Risk levels and recommendations

### Browse Expert Profiles

1. Go to the **Expert Profiles** tab
2. Filter by department or status
3. View detailed profiles with expertise areas

## Key Features Demo

### Expertise Scoring

The system uses advanced scoring that considers:
- **Recency**: Recent solutions are weighted higher
- **Solution Quality**: Solutions and documentation > questions
- **Endorsements**: Peer verifications boost scores
- **Interaction Count**: Volume of relevant interactions

### Ghost Knowledge Bridge 👻

Try searching for "Legacy API" to see the Ghost Knowledge Bridge in action:
- Expert "Michael Brown" is offboarded but was the top expert
- The system automatically finds "David Kim" as the closest apprentice
- David is recommended as the replacement expert

### Availability Tracking

Experts are ranked by both expertise AND availability:
- ✅ Available experts are highlighted in green
- ⏰ Experts in meetings are shown in yellow
- 👻 Offboarded experts are shown in red
- The system recommends available experts first

## Example Searches

Try these example topics:
- **AWS Billing**: See Sarah Chen (top expert, available)
- **Legacy API**: See Ghost Knowledge Bridge in action
- **Cost Optimization**: Multiple experts with different availability

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [BUILD_STRATEGY.md](BUILD_STRATEGY.md) for deployment options
- Review [REQUIREMENTS_DOC.md](REQUIREMENTS_DOC.md) for detailed requirements

## Troubleshooting

### Port Already in Use

```bash
streamlit run app.py --server.port 8502
```

### Module Not Found Error

Make sure you've installed all dependencies:
```bash
pip install -r requirements.txt
```

### No Experts Found

- The app uses mock data for demonstration
- Try the example topics: "AWS Billing", "Legacy API"
- Check that mock data is properly loaded

## Understanding the Scores

- **Expertise Score (0-100)**: Overall expertise on the topic
- **Recency Score**: How recent their interactions are
- **Solution Score**: Quality of solutions provided
- **Endorsement Score**: Peer verifications received
- **Interaction Count**: Number of relevant interactions

## Features Overview

- ✅ Expert search and ranking
- ✅ Expertise scoring engine
- ✅ Ghost Knowledge Bridge
- ✅ Availability tracking
- ✅ Knowledge gap detection
- ✅ Solution summaries
- 🚧 Slack/Jira integration (planned)
- 🚧 Calendar integration (planned)
- 🚧 Knowledge flow graph (planned)

Happy expert finding! 🌉
