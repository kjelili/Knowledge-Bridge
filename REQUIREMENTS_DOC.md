# KnowledgeBridge - Requirements Document

Based on KnowledgeB.docx

## App Name: KnowledgeBridge

## Core Requirements

### 1. The "Expertise Score" Engine (Beyond Vector Search)

KnowledgeBridge should weigh results based on:

- **Actionable Recency**: Someone who solved an AWS billing issue yesterday is more relevant than someone who did it in 2022.
- **Sentiment & Outcome Analysis**: Use LLMs to distinguish between someone asking a question ("How do I fix AWS?") and someone providing the solution ("Here is the fix for AWS...").
- **Endorsement Loops**: Allow users to "Verify" an expert after a chat. "Yes, Sarah helped me fix this."

### 2. Distinct Features to Beat the Competition

**A. The "Ghost Knowledge" Bridge**
- When an expert leaves the company, their "Silo" remains.
- Feature: If the top expert is an offboarded employee, KnowledgeBridge identifies their "closest apprentice"—the person who interacted most with that expert's documentation or threads.

**B. "Expert-Availability" Pulse**
- Don't just point to a person; point to their availability.
- Integration: Sync with O365/Google Calendar.
- Result: "John is the top expert, but he's in a meeting. Sarah is #2 and is currently 'Active' on Slack."

**C. Automated "Topic Sovereignty"**
- Instead of waiting for a query, KnowledgeBridge proactively identifies "Knowledge Gaps."
- Feature: It alerts managers: "We have 400 documents on 'Legacy API' but only 1 active employee who has contributed to them. You have a silo risk."

### 3. Robust Technical Architecture
- Handle the noise of Slack/Jira
- Enterprise-ready stack

### 4. The "Anti-Interrupt" Workflow
- Solution: Implement a "Knowledge Bounty" or "Triage" system.
- When a user runs /find_expert, the expert gets a subtle notification: "You've been identified as an expert for AWS Billing. Can you take a 5-min sync?" They can hit Accept, Busy, or Delegate to [Name].

### 5. Refined Build Strategy

**Phase 1 (The Mapper)**: Build the connectors and the expertise-scoring algorithm.

**Phase 2 (The Graph)**: Visualize how knowledge flows between departments (e.g., "Engineering knowledge is getting stuck before it reaches Sales").

**Phase 3 (The Synthesis)**: Instead of just naming the expert, KnowledgeBridge provides a 3-bullet point summary of that expert's past solutions to the specific problem.
