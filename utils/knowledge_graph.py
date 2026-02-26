"""
Knowledge Flow Graph Visualization.
Creates network graphs showing how knowledge flows between departments and experts.
"""

from typing import List, Dict, Optional, Tuple
from collections import defaultdict

# Optional imports for graph visualization
try:
    import networkx as nx
    NETWORKX_AVAILABLE = True
except ImportError:
    NETWORKX_AVAILABLE = False
    nx = None

try:
    import plotly.graph_objects as go
    import plotly.express as px
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    go = None
    px = None

from utils.data_models import Expert, KnowledgeInteraction


class KnowledgeGraphBuilder:
    """Builds knowledge flow graphs for visualization."""
    
    def __init__(self):
        if NETWORKX_AVAILABLE:
            self.graph = nx.DiGraph()  # Directed graph for knowledge flow
        else:
            self.graph = None
    
    def build_graph_from_interactions(
        self,
        experts: List[Expert],
        interactions: List[KnowledgeInteraction]
    ):
        """
        Build knowledge flow graph from interactions.
        
        Args:
            experts: List of experts
            interactions: List of knowledge interactions
        
        Returns:
            NetworkX directed graph
        """
        self.graph.clear()
        
        # Add expert nodes with attributes
        for expert in experts:
            self.graph.add_node(
                expert.id,
                name=expert.name,
                department=expert.department,
                status=expert.status.value,
                expertise_areas=expert.expertise_areas
            )
        
        # Add edges based on interactions
        # Edge represents knowledge flow (expert A helped expert B)
        interaction_edges = defaultdict(lambda: {"count": 0, "topics": set()})
        
        for interaction in interactions:
            expert_id = interaction.expert_id
            
            # Check linked experts (people who interacted in same thread)
            for linked_id in interaction.linked_expert_ids:
                if linked_id != expert_id and self.graph and linked_id in self.graph:
                    # Create edge from helper to helped
                    key = (expert_id, linked_id)
                    interaction_edges[key]["count"] += 1
                    interaction_edges[key]["topics"].add(interaction.topic)
            
            # Also consider thread/document interactions
            if interaction.thread_id:
                # Find other interactions in same thread
                thread_interactions = [
                    i for i in interactions
                    if i.thread_id == interaction.thread_id and i.expert_id != expert_id
                ]
                for other_interaction in thread_interactions:
                    # If this is a solution and other is a question, create edge
                    if (interaction.interaction_type.value == "solution" and 
                        other_interaction.interaction_type.value == "question"):
                        key = (expert_id, other_interaction.expert_id)
                        interaction_edges[key]["count"] += 1
                        interaction_edges[key]["topics"].add(interaction.topic)
        
        # Add edges to graph
        for (source, target), data in interaction_edges.items():
            self.graph.add_edge(
                source,
                target,
                weight=data["count"],
                topics=list(data["topics"])[:5]  # Limit topics
            )
        
        return self.graph
    
    def create_plotly_visualization(
        self,
        layout: str = "spring",
        node_size_attr: str = "expertise_count",
        edge_width_attr: str = "weight"
    ):
        """
        Create Plotly visualization of knowledge flow graph.
        
        Args:
            layout: Graph layout ("spring", "circular", "hierarchical")
            node_size_attr: Attribute to use for node size
            edge_width_attr: Attribute to use for edge width
        
        Returns:
            Plotly figure (or None if libraries not available)
        """
        if not NETWORKX_AVAILABLE or not PLOTLY_AVAILABLE:
            # Return placeholder
            try:
                import streamlit as st
                st.warning("📦 NetworkX and Plotly are required for graph visualization. Install with: pip install networkx plotly")
            except:
                pass
            return None
        
        if self.graph is None or len(self.graph.nodes()) == 0:
            # Return empty figure
            fig = go.Figure()
            fig.add_annotation(text="No graph data available", showarrow=False)
            return fig
        
        # Calculate layout positions
        if layout == "spring":
            pos = nx.spring_layout(self.graph, k=2, iterations=50)
        elif layout == "circular":
            pos = nx.circular_layout(self.graph)
        else:
            pos = nx.spring_layout(self.graph)
        
        # Prepare node data
        node_x = [pos[node][0] for node in self.graph.nodes()]
        node_y = [pos[node][1] for node in self.graph.nodes()]
        node_text = [self.graph.nodes[node].get("name", node) for node in self.graph.nodes()]
        node_info = [
            f"{self.graph.nodes[node].get('name', node)}<br>"
            f"Dept: {self.graph.nodes[node].get('department', 'N/A')}<br>"
            f"Status: {self.graph.nodes[node].get('status', 'N/A')}"
            for node in self.graph.nodes()
        ]
        
        # Color nodes by department
        departments = [self.graph.nodes[node].get("department", "Unknown") for node in self.graph.nodes()]
        unique_depts = list(set(departments))
        color_map = px.colors.qualitative.Set3[:len(unique_depts)]
        node_colors = [color_map[unique_depts.index(dept)] for dept in departments]
        
        # Prepare edge data
        edge_x = []
        edge_y = []
        edge_info = []
        
        for edge in self.graph.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
            
            weight = self.graph.edges[edge].get("weight", 1)
            topics = self.graph.edges[edge].get("topics", [])
            edge_info.append(f"Weight: {weight}<br>Topics: {', '.join(topics[:3])}")
        
        # Create edge trace
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=1, color='#888'),
            hoverinfo='none',
            mode='lines'
        )
        
        # Create node trace
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            text=node_text,
            textposition="middle center",
            hovertext=node_info,
            marker=dict(
                size=20,
                color=node_colors,
                line=dict(width=2, color='white')
            )
        )
        
        # Create figure
        fig = go.Figure(
            data=[edge_trace, node_trace],
            layout=go.Layout(
                title=dict(
                    text='Knowledge Flow Graph',
                    font=dict(size=16)
                ),
                showlegend=False,
                hovermode='closest',
                margin=dict(b=20, l=5, r=5, t=40),
                annotations=[
                    dict(
                        text="Nodes = Experts, Edges = Knowledge Flow",
                        showarrow=False,
                        xref="paper", yref="paper",
                        x=0.005, y=-0.002,
                        xanchor="left", yanchor="bottom",
                        font=dict(color="#888", size=12)
                    )
                ],
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
            )
        )
        
        return fig
    
    def analyze_knowledge_flow(self) -> Dict[str, any]:
        """
        Analyze knowledge flow patterns.
        
        Returns:
            Dictionary with analysis results
        """
        if not NETWORKX_AVAILABLE or self.graph is None:
            return {"error": "NetworkX not available. Install with: pip install networkx"}
        
        if len(self.graph.nodes()) == 0:
            return {"error": "No graph data"}
        
        # Calculate metrics
        in_degree = dict(self.graph.in_degree())
        out_degree = dict(self.graph.out_degree())
        
        # Find knowledge sources (high out_degree, low in_degree)
        sources = [
            node for node in self.graph.nodes()
            if out_degree.get(node, 0) > 2 and in_degree.get(node, 0) < 2
        ]
        
        # Find knowledge sinks (high in_degree, low out_degree)
        sinks = [
            node for node in self.graph.nodes()
            if in_degree.get(node, 0) > 2 and out_degree.get(node, 0) < 2
        ]
        
        # Find bottlenecks (high both in and out)
        bottlenecks = [
            node for node in self.graph.nodes()
            if in_degree.get(node, 0) > 3 and out_degree.get(node, 0) > 3
        ]
        
        # Department flow analysis
        dept_flow = defaultdict(lambda: {"out": 0, "in": 0})
        for edge in self.graph.edges():
            source_dept = self.graph.nodes[edge[0]].get("department", "Unknown")
            target_dept = self.graph.nodes[edge[1]].get("department", "Unknown")
            weight = self.graph.edges[edge].get("weight", 1)
            
            dept_flow[source_dept]["out"] += weight
            dept_flow[target_dept]["in"] += weight
        
        return {
            "total_nodes": len(self.graph.nodes()),
            "total_edges": len(self.graph.edges()),
            "knowledge_sources": sources,
            "knowledge_sinks": sinks,
            "bottlenecks": bottlenecks,
            "department_flow": dict(dept_flow),
            "analysis": {
                "sources_count": len(sources),
                "sinks_count": len(sinks),
                "bottlenecks_count": len(bottlenecks)
            }
        }
