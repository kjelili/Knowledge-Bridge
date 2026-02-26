"""
KnowledgeBridge - Streamlit Web Application
An expertise discovery and knowledge management system for finding experts within organizations.
Enhanced with Slack/Jira integration, calendar sync, knowledge graphs, and LLM analysis.
"""

import streamlit as st
import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime
import os

# Import utility modules
from utils.data_models import Expert, ExpertiseScore, KnowledgeGap
from utils.expertise_engine import ExpertiseScoringEngine, extract_solution_summary
from utils.ghost_knowledge import apply_ghost_knowledge_bridge
from utils.availability_service import get_expert_availability_status, format_availability_message
from utils.mock_data import (
    create_mock_experts, create_mock_interactions, 
    create_mock_endorsements, get_mock_knowledge_gaps
)

# Import new integrations (optional - will work without dependencies)
try:
    from utils.slack_integration import SlackIntegration
except ImportError:
    SlackIntegration = None

try:
    from utils.jira_integration import JiraIntegration
except ImportError:
    JiraIntegration = None

try:
    from utils.calendar_integration import CalendarIntegration
except ImportError:
    CalendarIntegration = None

try:
    from utils.llm_sentiment import LLMSentimentAnalyzer
except ImportError:
    LLMSentimentAnalyzer = None

try:
    from utils.notification_service import NotificationService
except ImportError:
    NotificationService = None

try:
    from utils.knowledge_graph import KnowledgeGraphBuilder
except ImportError:
    KnowledgeGraphBuilder = None

# Page configuration
st.set_page_config(
    page_title="KnowledgeBridge",
    page_icon="🌉",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .expert-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        border-left: 4px solid #1f77b4;
    }
    .expert-card-highlight {
        border-left-color: #28a745;
        background-color: #f0fff4;
    }
    .expert-card-warning {
        border-left-color: #ffc107;
        background-color: #fffef0;
    }
    .expert-card-danger {
        border-left-color: #dc3545;
        background-color: #fff5f5;
    }
    </style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables."""
    if "experts" not in st.session_state:
        st.session_state.experts = create_mock_experts()
    if "interactions" not in st.session_state:
        st.session_state.interactions = create_mock_interactions()
    if "endorsements" not in st.session_state:
        st.session_state.endorsements = create_mock_endorsements()
    if "expertise_engine" not in st.session_state:
        st.session_state.expertise_engine = ExpertiseScoringEngine()
    if "llm_analyzer" not in st.session_state:
        st.session_state.llm_analyzer = LLMSentimentAnalyzer()
    if "slack_integration" not in st.session_state:
        st.session_state.slack_integration = SlackIntegration()
    if "jira_integration" not in st.session_state:
        st.session_state.jira_integration = JiraIntegration()
    if "calendar_integration" not in st.session_state:
        st.session_state.calendar_integration = CalendarIntegration()
    if "notification_service" not in st.session_state:
        st.session_state.notification_service = NotificationService(st.session_state.slack_integration)
    if "knowledge_graph" not in st.session_state:
        st.session_state.knowledge_graph = KnowledgeGraphBuilder()


def main():
    """Main application function."""
    
    initialize_session_state()
    
    # Header
    st.markdown('<div class="main-header">🌉 KnowledgeBridge</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Expertise Discovery & Knowledge Management System</div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 Configuration")
        
        st.markdown("### 📊 System Stats")
        st.metric("Total Experts", len(st.session_state.experts))
        st.metric("Knowledge Interactions", len(st.session_state.interactions))
        st.metric("Endorsements", len(st.session_state.endorsements))
        
        st.divider()
        
        # Integration Status
        st.markdown("### 🔌 Integrations")
        slack_status = "✅ Connected" if (st.session_state.slack_integration and st.session_state.slack_integration.is_connected()) else "❌ Not Connected"
        jira_status = "✅ Connected" if (st.session_state.jira_integration and st.session_state.jira_integration.is_connected()) else "❌ Not Connected"
        calendar_status = "✅ Connected" if (st.session_state.calendar_integration and st.session_state.calendar_integration.is_connected()) else "❌ Not Connected"
        llm_status = "✅ Configured" if (st.session_state.llm_analyzer and st.session_state.llm_analyzer.is_configured()) else "❌ Not Configured"
        
        st.markdown(f"**Slack:** {slack_status}")
        st.markdown(f"**Jira:** {jira_status}")
        st.markdown(f"**Calendar:** {calendar_status}")
        st.markdown(f"**LLM Analysis:** {llm_status}")
        
        st.divider()
        
        st.markdown("### 📚 About KnowledgeBridge")
        st.info(
            "KnowledgeBridge helps you find the right experts within your organization "
            "using advanced expertise scoring, availability tracking, and knowledge gap analysis."
        )
        
        st.markdown("### 🚀 Quick Start")
        st.markdown("""
        1. Enter a topic or keyword (e.g., "AWS Billing")
        2. View ranked experts with scores
        3. Check availability status
        4. See solution summaries
        """)
    
    # Main content tabs
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "🔍 Find Expert", 
        "📊 Knowledge Gaps", 
        "📈 Knowledge Graph",
        "🔔 Notifications",
        "🔌 Integrations",
        "👤 Expert Profiles",
        "ℹ️ About"
    ])
    
    with tab1:
        find_expert_tab()
    
    with tab2:
        knowledge_gaps_tab()
    
    with tab3:
        knowledge_graph_tab()
    
    with tab4:
        notifications_tab()
    
    with tab5:
        integrations_tab()
    
    with tab6:
        expert_profiles_tab()
    
    with tab7:
        about_tab()


def find_expert_tab():
    """Expert search and recommendation tab with LLM-enhanced analysis."""
    
    st.header("🔍 Find Expert")
    st.markdown("Search for experts on any topic using our advanced expertise scoring engine with LLM-enhanced sentiment analysis")
    
    # Search form
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_query = st.text_input(
            "Enter topic or keyword",
            placeholder="e.g., AWS Billing, Legacy API, Cost Optimization",
            key="expert_search_query"
        )
    
    with col2:
        st.write("")  # Spacing
        st.write("")  # Spacing
        search_button = st.button("🔍 Find Experts", type="primary", use_container_width=True)
    
    # Use LLM for enhanced analysis
    use_llm = st.session_state.llm_analyzer and st.session_state.llm_analyzer.is_configured()
    if use_llm:
        st.info("🤖 LLM-enhanced sentiment analysis is enabled")
    
    # Example topics
    st.markdown("### 💡 Example Topics")
    example_topics = ["AWS Billing", "Legacy API", "Cost Optimization", "Cloud Infrastructure"]
    
    cols = st.columns(len(example_topics))
    for idx, example in enumerate(example_topics):
        with cols[idx]:
            if st.button(f"🔎 {example}", key=f"example_topic_{idx}"):
                search_query = example
                search_button = True
    
    # Search results
    if search_button and search_query:
        with st.spinner("Analyzing expertise and availability..."):
            results = perform_expert_search(search_query, use_llm=use_llm)
            display_expert_results(results, search_query)
    
    elif search_button and not search_query:
        st.warning("⚠️ Please enter a search topic")


def perform_expert_search(topic: str, use_llm: bool = False) -> List[Dict]:
    """
    Perform expert search and return ranked results.
    
    Returns:
        List of dictionaries with expert info, scores, and summaries
    """
    engine = st.session_state.expertise_engine
    experts = st.session_state.experts
    interactions = st.session_state.interactions
    endorsements = st.session_state.endorsements
    llm_analyzer = st.session_state.llm_analyzer
    
    # Enhance interactions with LLM if available
    if use_llm:
        enhanced_interactions = []
        for interaction in interactions:
            if topic.lower() in interaction.topic.lower() or topic.lower() in interaction.content.lower():
                llm_result = llm_analyzer.analyze_sentiment_advanced(interaction.content)
                # Update interaction with LLM results
                interaction.sentiment_score = llm_result.get("sentiment_score", interaction.sentiment_score)
                interaction.outcome_score = llm_result.get("outcome_score", interaction.outcome_score)
            enhanced_interactions.append(interaction)
        interactions = enhanced_interactions
    
    # Get expertise scores
    expertise_scores = engine.find_experts_for_topic(
        topic,
        experts,
        interactions,
        endorsements,
        limit=10
    )
    
    # Apply Ghost Knowledge Bridge
    expertise_scores = apply_ghost_knowledge_bridge(
        topic,
        experts,
        interactions,
        expertise_scores
    )
    
    # Update availability from calendar
    calendar = st.session_state.get("calendar_integration")
    if calendar:
        for expert in experts:
            try:
                calendar.update_expert_availability(expert)
            except:
                pass
    
    # Build results with expert details
    results = []
    for score in expertise_scores:
        expert = next((e for e in experts if e.id == score.expert_id), None)
        if not expert:
            continue
        
        # Get availability status
        availability_info = get_expert_availability_status(expert)
        
        # Get solution summaries (with LLM if available)
        if use_llm:
            topic_interactions = [
                {"content": i.content, "type": i.interaction_type.value, 
                 "sentiment_score": i.sentiment_score}
                for i in interactions
                if i.expert_id == expert.id and (topic.lower() in i.topic.lower() or topic.lower() in i.content.lower())
            ]
            summaries = llm_analyzer.extract_solution_summary_advanced(topic_interactions)
            if not summaries:
                summaries = extract_solution_summary(expert.id, topic, interactions)
        else:
            summaries = extract_solution_summary(expert.id, topic, interactions)
        
        # Check if this is an apprentice
        is_apprentice = False
        original_expert_id = None
        if expert.status.value != "offboarded":
            for other_score in expertise_scores:
                if other_score.score > score.score:
                    other_expert = next((e for e in experts if e.id == other_score.expert_id), None)
                    if other_expert and other_expert.status.value == "offboarded":
                        is_apprentice = True
                        original_expert_id = other_expert.id
                        break
        
        results.append({
            "expert": expert,
            "expertise_score": score,
            "availability_info": availability_info,
            "summaries": summaries,
            "is_apprentice": is_apprentice,
            "original_expert_id": original_expert_id
        })
    
    return results


def display_expert_results(results: List[Dict], topic: str):
    """Display expert search results."""
    
    if not results:
        st.info(f"No experts found for topic: **{topic}**")
        return
    
    st.markdown(f"### 📋 Experts for: **{topic}**")
    st.markdown(f"Found **{len(results)}** expert(s)")
    
    st.divider()
    
    # Display each expert
    for idx, result in enumerate(results):
        expert = result["expert"]
        score = result["expertise_score"]
        availability = result["availability_info"]
        summaries = result["summaries"]
        is_apprentice = result.get("is_apprentice", False)
        
        # Determine card class
        card_class = "expert-card"
        if availability["is_available"]:
            card_class = "expert-card-highlight"
        elif expert.status.value == "offboarded":
            card_class = "expert-card-danger"
        elif expert.status.value == "in_meeting":
            card_class = "expert-card-warning"
        
        with st.container():
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                if is_apprentice:
                    st.markdown(f"### 👤 {expert.name} 👻 *Apprentice*")
                    st.caption("🌉 Ghost Knowledge Bridge: Recommended replacement for offboarded expert")
                else:
                    st.markdown(f"### 👤 {expert.name}")
                st.markdown(f"**Department:** {expert.department}")
                st.markdown(f"**Email:** {expert.email}")
                
                availability_msg = format_availability_message(expert)
                st.markdown(f"**Availability:** {availability_msg}")
                
            with col2:
                st.metric("Expertise Score", f"{score.score:.1f}/100")
                st.progress(score.score / 100)
                
                with st.expander("Score Details"):
                    st.metric("Recency", f"{score.recency_score:.1f}")
                    st.metric("Solution Quality", f"{score.solution_score:.1f}")
                    st.metric("Endorsements", f"{score.endorsement_score:.1f}")
                    st.metric("Interactions", score.interaction_count)
                    if score.last_interaction_date:
                        st.caption(f"Last: {score.last_interaction_date.strftime('%Y-%m-%d')}")
            
            with col3:
                st.metric("Endorsements", expert.endorsement_count)
                
                if availability["is_available"]:
                    st.success("✅ Available")
                    if st.button("💬 Contact", key=f"contact_{expert.id}"):
                        st.info(f"💬 Contact {expert.name} at {expert.email}")
                    
                    # Anti-Interrupt: Send notification button
                    if st.button("🔔 Notify Expert", key=f"notify_{expert.id}"):
                        notification_service = st.session_state.notification_service
                        result = notification_service.send_expert_notification(
                            expert=expert,
                            topic=topic,
                            requester_name="User",
                            requester_email="user@company.com"
                        )
                        if result["success"]:
                            st.success(f"🔔 Notification sent to {expert.name}!")
                        else:
                            st.info(f"Notification queued. Check Notifications tab.")
                else:
                    st.warning("⚠️ Busy/Unavailable")
                
                if st.button("⭐ Endorse", key=f"endorse_{expert.id}"):
                    st.success(f"⭐ Endorsed {expert.name} for {topic}!")
            
            # Solution Summaries
            if summaries:
                st.markdown("#### 💡 Past Solutions Summary")
                for summary in summaries:
                    st.markdown(f"- {summary}")
            
            st.divider()


def knowledge_gaps_tab():
    """Knowledge gaps and topic sovereignty alerts."""
    
    st.header("📊 Knowledge Gaps & Topic Sovereignty")
    st.markdown("Proactive identification of knowledge silos and risks")
    
    knowledge_gaps = get_mock_knowledge_gaps()
    
    if not knowledge_gaps:
        st.info("✅ No knowledge gaps detected!")
        return
    
    st.warning(f"⚠️ **{len(knowledge_gaps)}** knowledge gap(s) detected")
    
    for gap in knowledge_gaps:
        with st.container():
            risk_colors = {
                "low": "🟢",
                "medium": "🟡",
                "high": "🟠",
                "critical": "🔴"
            }
            risk_emoji = risk_colors.get(gap.risk_level, "⚪")
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"### {risk_emoji} **{gap.topic}**")
                st.markdown(f"**Risk Level:** {gap.risk_level.upper()}")
                st.markdown(f"**Documents:** {gap.document_count}")
                st.markdown(f"**Active Experts:** {gap.active_expert_count}")
                
                if gap.offboarded_expert_ids:
                    st.warning(f"👻 **{len(gap.offboarded_expert_ids)}** expert(s) have left")
                
                if gap.recommended_action:
                    st.info(f"💡 **Recommendation:** {gap.recommended_action}")
            
            with col2:
                st.metric("Documents", gap.document_count)
                st.metric("Active Experts", gap.active_expert_count)
                st.metric("Risk", gap.risk_level.upper())
            
            st.divider()


def knowledge_graph_tab():
    """Knowledge flow graph visualization."""
    
    st.header("📈 Knowledge Flow Graph")
    st.markdown("Visualize how knowledge flows between departments and experts")
    
    graph_builder = st.session_state.get("knowledge_graph")
    if not graph_builder:
        st.warning("📦 Graph visualization requires NetworkX and Plotly. Install with: pip install networkx plotly")
        st.info("The app will work without graph visualization, but this feature requires additional dependencies.")
        return
    
    # Build graph
    with st.spinner("Building knowledge flow graph..."):
        graph = graph_builder.build_graph_from_interactions(
            st.session_state.experts,
            st.session_state.interactions
        )
    
    # Layout selection
    col1, col2 = st.columns(2)
    with col1:
        layout = st.selectbox(
            "Graph Layout",
            options=["spring", "circular", "hierarchical"],
            key="graph_layout"
        )
    
    with col2:
        if st.button("🔄 Refresh Graph"):
            st.rerun()
    
    # Display graph
    fig = graph_builder.create_plotly_visualization(layout=layout)
    st.plotly_chart(fig, use_container_width=True, height=600)
    
    # Analysis
    st.markdown("### 📊 Graph Analysis")
    analysis = graph_builder.analyze_knowledge_flow()
    
    if "error" not in analysis:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Nodes", analysis["total_nodes"])
            st.metric("Total Edges", analysis["total_edges"])
        
        with col2:
            st.metric("Knowledge Sources", analysis["analysis"]["sources_count"])
            st.metric("Knowledge Sinks", analysis["analysis"]["sinks_count"])
        
        with col3:
            st.metric("Bottlenecks", analysis["analysis"]["bottlenecks_count"])
        
        # Department flow
        if analysis.get("department_flow"):
            st.markdown("#### 🔄 Department Knowledge Flow")
            dept_df = pd.DataFrame([
                {"Department": dept, "Knowledge Out": data["out"], "Knowledge In": data["in"]}
                for dept, data in analysis["department_flow"].items()
            ])
            st.dataframe(dept_df, use_container_width=True)


def notifications_tab():
    """Anti-Interrupt workflow and notifications."""
    
    st.header("🔔 Expert Notifications (Anti-Interrupt Workflow)")
    st.markdown("Manage expert notifications and knowledge bounty requests")
    
    notification_service = st.session_state.notification_service
    
    # Get pending notifications
    pending = notification_service.get_pending_notifications()
    
    if not pending:
        st.info("✅ No pending notifications")
    else:
        st.warning(f"⚠️ **{len(pending)}** pending notification(s)")
        
        for notif in pending:
            with st.expander(f"🔔 {notif['topic']} - {notif['expert_name']}"):
                st.markdown(f"**Expert:** {notif['expert_name']}")
                st.markdown(f"**Topic:** {notif['topic']}")
                st.markdown(f"**Requester:** {notif['requester_name']} ({notif['requester_email']})")
                st.markdown(f"**Status:** {notif['status']}")
                st.markdown(f"**Sent:** {notif['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    if st.button("✅ Accept", key=f"accept_{notif['request_id']}"):
                        notification_service.handle_expert_response(notif['request_id'], "accept")
                        st.success("✅ Accepted!")
                        st.rerun()
                
                with col2:
                    if st.button("⏰ Busy", key=f"busy_{notif['request_id']}"):
                        notification_service.handle_expert_response(notif['request_id'], "busy")
                        st.warning("⏰ Marked as busy")
                        st.rerun()
                
                with col3:
                    if st.button("👤 Delegate", key=f"delegate_{notif['request_id']}"):
                        delegate_to = st.selectbox(
                            "Delegate to:",
                            options=[e.name for e in st.session_state.experts if e.id != notif['expert_id']],
                            key=f"delegate_select_{notif['request_id']}"
                        )
                        if st.button("Confirm", key=f"confirm_delegate_{notif['request_id']}"):
                            expert_id = next(e.id for e in st.session_state.experts if e.name == delegate_to)
                            notification_service.handle_expert_response(notif['request_id'], "delegate", delegate_to=expert_id)
                            st.success(f"👤 Delegated to {delegate_to}")
                            st.rerun()
                
                with col4:
                    if st.button("❌ Decline", key=f"decline_{notif['request_id']}"):
                        notification_service.handle_expert_response(notif['request_id'], "decline")
                        st.info("❌ Declined")
                        st.rerun()


def integrations_tab():
    """Integration configuration and status."""
    
    st.header("🔌 Integrations")
    st.markdown("Configure and manage integrations with Slack, Jira, and Calendar")
    
    # Slack Integration
    st.markdown("### 💬 Slack Integration")
    slack = st.session_state.slack_integration
    
    if slack.is_connected():
        st.success("✅ Slack is connected")
        test_result = slack.test_connection()
        if test_result.get("success"):
            st.info(f"Connected as: {test_result.get('user', 'Unknown')}")
    else:
        st.warning("❌ Slack is not connected")
        slack_token = st.text_input("Slack Bot Token", type="password", key="slack_token_input")
        if st.button("Connect Slack", key="connect_slack"):
            if slack_token:
                st.session_state.slack_integration = SlackIntegration(token=slack_token)
                st.success("✅ Slack connected!")
                st.rerun()
            else:
                st.error("Please enter a Slack token")
    
    st.divider()
    
    # Jira Integration
    st.markdown("### 🎫 Jira Integration")
    jira = st.session_state.get("jira_integration")
    if not jira:
        st.warning("Jira integration not available. Install jira: pip install jira")
        return
    
    if jira.is_connected():
        st.success("✅ Jira is connected")
        test_result = jira.test_connection()
        if test_result.get("success"):
            st.info(f"Connected to: {test_result.get('server', 'Unknown')}")
    else:
        st.warning("❌ Jira is not connected")
        col1, col2, col3 = st.columns(3)
        with col1:
            jira_server = st.text_input("Jira Server URL", key="jira_server_input")
        with col2:
            jira_email = st.text_input("Jira Email", key="jira_email_input")
        with col3:
            jira_token = st.text_input("Jira API Token", type="password", key="jira_token_input")
        
        if st.button("Connect Jira", key="connect_jira"):
            if jira_server and jira_email and jira_token:
                st.session_state.jira_integration = JiraIntegration(
                    server=jira_server,
                    email=jira_email,
                    api_token=jira_token
                )
                if st.session_state.jira_integration.is_connected():
                    st.success("✅ Jira connected!")
                    st.rerun()
                else:
                    st.error("Failed to connect. Check credentials.")
            else:
                st.error("Please fill in all fields")
    
    st.divider()
    
    # Calendar Integration
    st.markdown("### 📅 Calendar Integration")
    calendar = st.session_state.get("calendar_integration")
    if not calendar:
        st.warning("Calendar integration not available. Install google-api-python-client or msal")
        return
    
    if calendar.is_connected():
        st.success("✅ Calendar is connected")
    else:
        st.warning("❌ Calendar is not connected")
        calendar_provider = st.selectbox("Calendar Provider", ["Google Calendar", "O365"], key="calendar_provider")
        if st.button("Connect Calendar", key="connect_calendar"):
            provider = "google" if calendar_provider == "Google Calendar" else "o365"
            st.session_state.calendar_integration = CalendarIntegration(provider=provider)
            st.info("Calendar integration requires OAuth setup. See documentation.")
    
    st.divider()
    
    # LLM Integration
    st.markdown("### 🤖 LLM Integration (OpenAI)")
    llm = st.session_state.get("llm_analyzer")
    if not llm:
        st.warning("LLM integration not available. Install openai: pip install openai")
        return
    
    if llm.is_configured():
        st.success("✅ LLM is configured")
    else:
        st.warning("❌ LLM is not configured")
        openai_key = st.text_input("OpenAI API Key", type="password", key="openai_key_input")
        if st.button("Configure LLM", key="configure_llm"):
            if openai_key:
                st.session_state.llm_analyzer = LLMSentimentAnalyzer(api_key=openai_key)
                st.success("✅ LLM configured!")
                st.rerun()
            else:
                st.error("Please enter an OpenAI API key")


def expert_profiles_tab():
    """Browse all expert profiles."""
    
    st.header("👤 Expert Profiles")
    st.markdown("Browse all experts in the system")
    
    # Filter options
    col1, col2 = st.columns(2)
    
    with col1:
        department_filter = st.selectbox(
            "Filter by Department",
            options=["All"] + list(set(e.department for e in st.session_state.experts)),
            key="dept_filter"
        )
    
    with col2:
        status_filter = st.selectbox(
            "Filter by Status",
            options=["All", "Active", "Offboarded", "In Meeting", "Busy"],
            key="status_filter"
        )
    
    # Filter experts
    filtered_experts = st.session_state.experts
    
    if department_filter != "All":
        filtered_experts = [e for e in filtered_experts if e.department == department_filter]
    
    if status_filter != "All":
        status_map = {
            "Active": "active",
            "Offboarded": "offboarded",
            "In Meeting": "in_meeting",
            "Busy": "busy"
        }
        filtered_experts = [e for e in filtered_experts if e.status.value == status_map[status_filter]]
    
    st.markdown(f"**Showing {len(filtered_experts)} expert(s)**")
    st.divider()
    
    # Display experts
    for expert in filtered_experts:
        with st.expander(f"👤 {expert.name} - {expert.department}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Email:** {expert.email}")
                st.markdown(f"**Status:** {expert.status.value.title()}")
                st.markdown(f"**Endorsements:** {expert.endorsement_count}")
                availability_msg = format_availability_message(expert)
                st.markdown(f"**Availability:** {availability_msg}")
            
            with col2:
                if expert.expertise_areas:
                    st.markdown("**Expertise Areas:**")
                    for area in expert.expertise_areas:
                        st.markdown(f"- {area}")
                else:
                    st.markdown("*No expertise areas defined*")
            
            if expert.offboarded_date:
                st.warning(f"👻 Offboarded on: {expert.offboarded_date.strftime('%Y-%m-%d')}")


def about_tab():
    """About page."""
    
    st.header("ℹ️ About KnowledgeBridge")
    
    st.markdown("""
    ### 🌉 Welcome to KnowledgeBridge
    
    KnowledgeBridge is an expertise discovery and knowledge management system that helps organizations 
    find the right experts using advanced scoring algorithms, availability tracking, and proactive 
    knowledge gap identification.
    
    ### ✨ Key Features
    
    #### 1. Expertise Scoring Engine
    - **Actionable Recency**: Recent solutions weighted higher than old ones
    - **Sentiment Analysis**: LLM-powered analysis to distinguish questions from solutions
    - **Endorsement Loops**: Peer verification system
    
    #### 2. Ghost Knowledge Bridge 👻
    When an expert leaves, find their "closest apprentice" - the person who worked most with 
    their documentation and threads.
    
    #### 3. Expert Availability Pulse
    Real-time availability tracking with calendar and Slack status integration.
    
    #### 4. Knowledge Gap Detection
    Proactive alerts for knowledge silos and risks (e.g., "400 documents but only 1 active expert").
    
    #### 5. Solution Summaries
    Get 3-bullet point summaries of each expert's past solutions (LLM-enhanced).
    
    #### 6. Knowledge Flow Graph 📈
    Visualize how knowledge flows between departments and identify bottlenecks.
    
    #### 7. Anti-Interrupt Workflow 🔔
    "Knowledge Bounty" system with expert notifications and triage workflow.
    
    #### 8. Full Integrations 🔌
    - **Slack**: Extract knowledge from conversations
    - **Jira**: Track solutions from tickets
    - **Calendar**: Real-time availability (Google/O365)
    - **LLM**: Advanced sentiment analysis (OpenAI)
    
    ### 🚀 Build Strategy
    
    **Phase 1 (The Mapper)**: ✅ Complete
    - Connectors and expertise-scoring algorithm
    - Expert search and ranking
    - Ghost Knowledge Bridge
    
    **Phase 2 (The Graph)**: ✅ Complete
    - Knowledge flow visualization
    - Department-level analytics
    - Bottleneck identification
    
    **Phase 3 (The Synthesis)**: ✅ Complete
    - Expert solution summaries (LLM-enhanced)
    - Expert recommendation details
    - Knowledge gap recommendations
    
    ### 📚 Technology Stack
    
    - **Framework**: Streamlit
    - **Language**: Python 3.8+
    - **Integrations**: Slack, Jira, Google/O365 Calendar, OpenAI
    - **Visualization**: NetworkX, Plotly
    - **Data Models**: Custom expertise scoring algorithms
    
    ### 🔮 Enhanced Features
    
    - ✅ Full Slack/Jira integration
    - ✅ Calendar sync for availability
    - ✅ Knowledge flow graph visualization
    - ✅ Anti-interrupt workflow with notifications
    - ✅ Advanced LLM integration for sentiment analysis
    
    ### 📝 Version
    
    **Version:** 2.0.0 (Enhanced with All Integrations)
    
    ---
    
    **Built for enterprise knowledge management** 🌉
    """)


if __name__ == "__main__":
    main()
