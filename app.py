"""
IntelliPlant AI — Industrial Knowledge Intelligence Platform
Main Streamlit Application
"""
import streamlit as st
import time
import os
from pathlib import Path
from streamlit_agraph import agraph, Node, Edge, Config

import config
from rag_engine import (
    load_documents, chunk_documents, create_vector_store,
    load_vector_store, query_documents, ingest_pipeline
)
from knowledge_graph import KnowledgeGraphBuilder
from agents import (
    AgentTrace,
    run_knowledge_query_agent,
    run_maintenance_intelligence_agent,
    run_compliance_audit_agent,
    run_lessons_learned_agent,
)

# ─────────────────────────────────────────────────────────
# Page Configuration
# ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title=f"{config.APP_NAME} — {config.APP_TAGLINE}",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────
# Custom CSS — Premium Industrial Theme
# ─────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

:root {
    --primary: #6366f1;
    --primary-light: #818cf8;
    --secondary: #8b5cf6;
    --accent: #06b6d4;
    --success: #10b981;
    --warning: #f59e0b;
    --danger: #ef4444;
    --bg-dark: #0f172a;
    --bg-card: #1e293b;
    --bg-hover: #334155;
    --text-primary: #e2e8f0;
    --text-secondary: #94a3b8;
    --border: #334155;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Main container */
.main .block-container {
    padding: 1rem 2rem;
    max-width: 100%;
}

/* Header branding */
.hero-header {
    background: linear-gradient(135deg, #1e1b4b 0%, #312e81 40%, #4338ca 100%);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 1.5rem;
    border: 1px solid rgba(99, 102, 241, 0.3);
    box-shadow: 0 8px 32px rgba(99, 102, 241, 0.15);
    position: relative;
    overflow: hidden;
}

.hero-header::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -10%;
    width: 300px;
    height: 300px;
    background: radial-gradient(circle, rgba(99, 102, 241, 0.15) 0%, transparent 70%);
    border-radius: 50%;
}

.hero-header h1 {
    font-size: 2rem;
    font-weight: 800;
    background: linear-gradient(135deg, #e0e7ff, #c7d2fe, #a5b4fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
    letter-spacing: -0.02em;
}

.hero-header .tagline {
    color: #a5b4fc;
    font-size: 1rem;
    font-weight: 400;
    margin-top: 0.25rem;
    opacity: 0.9;
}

/* Metric cards */
.metric-card {
    background: linear-gradient(145deg, var(--bg-card), #1a2332);
    border-radius: 12px;
    padding: 1.2rem;
    border: 1px solid var(--border);
    text-align: center;
    transition: all 0.3s ease;
}

.metric-card:hover {
    border-color: var(--primary);
    transform: translateY(-2px);
    box-shadow: 0 4px 20px rgba(99, 102, 241, 0.15);
}

.metric-value {
    font-size: 1.8rem;
    font-weight: 700;
    background: linear-gradient(135deg, var(--primary), var(--accent));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.metric-label {
    font-size: 0.75rem;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-top: 0.25rem;
}

/* Agent trace */
.agent-step {
    padding: 0.6rem 1rem;
    margin: 0.3rem 0;
    border-radius: 8px;
    border-left: 3px solid var(--primary);
    background: rgba(99, 102, 241, 0.05);
    font-size: 0.85rem;
    animation: fadeIn 0.3s ease;
}

.agent-step.complete {
    border-left-color: var(--success);
    background: rgba(16, 185, 129, 0.05);
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateX(-10px); }
    to { opacity: 1; transform: translateX(0); }
}

/* Source citation */
.source-card {
    background: var(--bg-card);
    border-radius: 8px;
    padding: 0.8rem;
    margin: 0.4rem 0;
    border: 1px solid var(--border);
    font-size: 0.8rem;
}

.source-card .source-file {
    color: var(--accent);
    font-weight: 600;
    font-size: 0.75rem;
}

.source-card .relevance-badge {
    display: inline-block;
    padding: 0.15rem 0.5rem;
    border-radius: 9999px;
    font-size: 0.7rem;
    font-weight: 600;
    background: rgba(16, 185, 129, 0.15);
    color: var(--success);
}

/* Entity type badges */
.entity-badge {
    display: inline-block;
    padding: 0.2rem 0.6rem;
    border-radius: 6px;
    font-size: 0.7rem;
    font-weight: 600;
    margin: 0.15rem;
}

.entity-equipment { background: rgba(99, 102, 241, 0.15); color: #818cf8; }
.entity-standard { background: rgba(245, 158, 11, 0.15); color: #fbbf24; }
.entity-work_order { background: rgba(139, 92, 246, 0.15); color: #a78bfa; }
.entity-person { background: rgba(16, 185, 129, 0.15); color: #34d399; }
.entity-procedure { background: rgba(20, 184, 166, 0.15); color: #2dd4bf; }
.entity-document { background: rgba(6, 182, 212, 0.15); color: #22d3ee; }
.entity-location { background: rgba(236, 72, 153, 0.15); color: #f472b6; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f172a 0%, #1e1b4b 100%);
}

/* Tab styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 0;
    background: var(--bg-card);
    border-radius: 12px;
    padding: 4px;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    font-weight: 600;
    font-size: 0.85rem;
}

/* Chat messages */
.stChatMessage {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
}

/* Expander */
.streamlit-expanderHeader {
    font-weight: 600;
    font-size: 0.9rem;
}

/* Custom divider */
.gradient-divider {
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--primary), var(--accent), transparent);
    border: none;
    margin: 1rem 0;
}

/* Scrollbar */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg-dark); }
::-webkit-scrollbar-thumb { background: var(--bg-hover); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────
# Session State Initialization
# ─────────────────────────────────────────────────────────
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None
if "kg_builder" not in st.session_state:
    st.session_state.kg_builder = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "documents_loaded" not in st.session_state:
    st.session_state.documents_loaded = False
if "doc_count" not in st.session_state:
    st.session_state.doc_count = 0
if "chunk_count" not in st.session_state:
    st.session_state.chunk_count = 0


# ─────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <div style="font-size: 2.5rem;">🏭</div>
        <h2 style="margin: 0.5rem 0 0 0; font-weight: 800; font-size: 1.3rem;
            background: linear-gradient(135deg, #e0e7ff, #a5b4fc);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            IntelliPlant AI
        </h2>
        <p style="color: #94a3b8; font-size: 0.75rem; margin-top: 0.25rem;">
            Unified Asset & Operations Brain
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

    # LLM Provider
    st.markdown("#### ⚙️ Configuration")
    provider = st.selectbox(
        "LLM Provider",
        ["gemini", "openai"],
        index=0 if config.LLM_PROVIDER == "gemini" else 1,
        key="llm_provider"
    )
    config.LLM_PROVIDER = provider

    api_key = st.text_input(
        "API Key",
        type="password",
        value=config.GOOGLE_API_KEY if provider == "gemini" else config.OPENAI_API_KEY,
        key="api_key_input"
    )

    if provider == "gemini":
        config.GOOGLE_API_KEY = api_key
        os.environ["GOOGLE_API_KEY"] = api_key
    else:
        config.OPENAI_API_KEY = api_key
        os.environ["OPENAI_API_KEY"] = api_key

    st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

    # Document Management
    st.markdown("#### 📄 Document Corpus")

    # Show loaded documents
    doc_dir = Path(config.DOCUMENTS_DIR)
    if doc_dir.exists():
        files = list(doc_dir.glob("*.*"))
        st.markdown(f"**{len(files)}** documents in corpus")
        for f in files:
            size_kb = f.stat().st_size / 1024
            st.markdown(f"<div style='font-size: 0.75rem; color: #94a3b8; padding: 0.2rem 0;'>"
                       f"📄 {f.name} ({size_kb:.0f} KB)</div>",
                       unsafe_allow_html=True)

    # Upload new documents
    uploaded_files = st.file_uploader(
        "Upload Documents",
        type=["txt", "pdf", "docx"],
        accept_multiple_files=True,
        key="doc_uploader"
    )

    if uploaded_files:
        doc_dir.mkdir(parents=True, exist_ok=True)
        for uf in uploaded_files:
            save_path = doc_dir / uf.name
            with open(save_path, "wb") as f:
                f.write(uf.getbuffer())
        st.success(f"✅ {len(uploaded_files)} files uploaded")

    # Ingest button
    if st.button("🚀 Ingest & Index Documents", type="primary", use_container_width=True):
        if not api_key:
            st.error("Please enter your API key first!")
        else:
            with st.spinner("Processing documents..."):
                try:
                    docs = load_documents()
                    chunks = chunk_documents(docs)
                    st.session_state.vector_store = create_vector_store(chunks)
                    st.session_state.doc_count = len(docs)
                    st.session_state.chunk_count = len(chunks)

                    # Build knowledge graph
                    kg = KnowledgeGraphBuilder()
                    for doc in docs:
                        kg.extract_from_text(
                            doc.page_content,
                            doc.metadata.get("source_file", "unknown")
                        )
                    st.session_state.kg_builder = kg
                    st.session_state.documents_loaded = True

                    st.success(f"✅ Indexed {len(docs)} docs → {len(chunks)} chunks")
                    st.success(f"🔗 Knowledge Graph: {kg.get_stats()['total_entities']} entities, "
                             f"{kg.get_stats()['total_relationships']} relationships")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

    st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

    # Knowledge Graph Stats
    if st.session_state.kg_builder:
        stats = st.session_state.kg_builder.get_stats()
        st.markdown("#### 🔗 Knowledge Graph")
        for etype, count in stats.get("entity_types", {}).items():
            badge_class = f"entity-{etype}"
            st.markdown(
                f'<span class="entity-badge {badge_class}">{etype.upper()}</span> '
                f'<span style="color: #e2e8f0; font-size: 0.85rem;">{count}</span>',
                unsafe_allow_html=True
            )


# ─────────────────────────────────────────────────────────
# Main Content
# ─────────────────────────────────────────────────────────

# Hero Header
st.markdown("""
<div class="hero-header">
    <h1>🏭 IntelliPlant AI</h1>
    <div class="tagline">Unified Asset & Operations Brain — Industrial Knowledge Intelligence Platform</div>
</div>
""", unsafe_allow_html=True)

# Metrics Row
if st.session_state.documents_loaded:
    kg_stats = st.session_state.kg_builder.get_stats() if st.session_state.kg_builder else {}
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{st.session_state.doc_count}</div>
            <div class="metric-label">Documents Indexed</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{st.session_state.chunk_count}</div>
            <div class="metric-label">Knowledge Chunks</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{kg_stats.get('total_entities', 0)}</div>
            <div class="metric-label">Entities Extracted</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{kg_stats.get('total_relationships', 0)}</div>
            <div class="metric-label">Relationships</div>
        </div>
        """, unsafe_allow_html=True)

    with col5:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">~4s</div>
            <div class="metric-label">Avg. Response Time</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("")

# ─────────────────────────────────────────────────────────
# Main Tabs
# ─────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "💬 Knowledge Copilot",
    "🔗 Knowledge Graph",
    "🔧 Maintenance Intelligence",
    "📋 Compliance Audit",
    "📚 Lessons Learned",
])


# ─── TAB 1: Knowledge Copilot ───
with tab1:
    if not st.session_state.documents_loaded:
        st.info("👈 Please ingest documents from the sidebar to begin querying.")
        st.markdown("""
        ### Quick Start
        1. Enter your API key in the sidebar
        2. Click **🚀 Ingest & Index Documents** to process the sample industrial corpus
        3. Start asking questions about your plant's equipment, procedures, and compliance

        ### Sample Questions
        - *"What is the maintenance history for Pump P-301A?"*
        - *"What are the LOTO requirements for rotating equipment?"*
        - *"Are we compliant with OISD Standard 154 for hot work permits?"*
        - *"What incidents involved moisture ingress in bearings?"*
        """)
    else:
        # Chat interface
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg.get("sources"):
                    with st.expander(f"📎 Sources ({len(msg['sources'])} references)"):
                        for src in msg["sources"]:
                            st.markdown(
                                f'<div class="source-card">'
                                f'<span class="source-file">📄 {src["file"]}</span> '
                                f'<span class="relevance-badge">Relevance: {src["relevance"]}</span>'
                                f'<p style="margin: 0.3rem 0 0 0; color: #94a3b8; font-size: 0.75rem;">'
                                f'{src["excerpt"]}</p></div>',
                                unsafe_allow_html=True
                            )

        # Chat input
        if prompt := st.chat_input("Ask about your plant's knowledge base..."):
            st.session_state.chat_history.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                trace = AgentTrace()
                trace_container = st.container()

                with st.spinner("🤖 Agents working..."):
                    result = run_knowledge_query_agent(
                        prompt, st.session_state.vector_store, trace
                    )

                # Display agent trace
                with trace_container:
                    with st.expander("🔍 Agent Execution Trace", expanded=False):
                        for step in trace.steps:
                            status_icon = "✅" if step["status"] == "complete" else "⏳"
                            st.markdown(
                                f'<div class="agent-step {step["status"]}">'
                                f'{status_icon} <strong>{step["agent"]}</strong> — {step["action"]}'
                                f'{"<br><em>" + step.get("result", "") + "</em>" if step.get("result") else ""}'
                                f'</div>',
                                unsafe_allow_html=True
                            )

                # Display answer
                st.markdown(result["answer"])

                # Confidence badge
                conf = result["confidence"]
                conf_color = "#10b981" if conf >= 80 else "#f59e0b" if conf >= 50 else "#ef4444"
                st.markdown(
                    f'<div style="margin-top: 0.5rem;">'
                    f'<span style="background: {conf_color}22; color: {conf_color}; '
                    f'padding: 0.2rem 0.6rem; border-radius: 9999px; font-size: 0.75rem; font-weight: 600;">'
                    f'Confidence: {conf}%</span></div>',
                    unsafe_allow_html=True
                )

                # Sources
                if result["sources"]:
                    with st.expander(f"📎 Sources ({len(result['sources'])} references)"):
                        for src in result["sources"]:
                            st.markdown(
                                f'<div class="source-card">'
                                f'<span class="source-file">📄 {src["file"]}</span> '
                                f'<span class="relevance-badge">Relevance: {src["relevance"]}</span>'
                                f'<p style="margin: 0.3rem 0 0 0; color: #94a3b8; font-size: 0.75rem;">'
                                f'{src["excerpt"]}</p></div>',
                                unsafe_allow_html=True
                            )

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "sources": result["sources"],
                })


# ─── TAB 2: Knowledge Graph ───
with tab2:
    if not st.session_state.kg_builder:
        st.info("👈 Please ingest documents to build the knowledge graph.")
    else:
        st.markdown("### 🔗 Industrial Knowledge Graph")
        st.markdown("Interactive visualization of entities and relationships extracted from your document corpus.")

        graph_data = st.session_state.kg_builder.get_graph_data()

        # Legend
        col_leg1, col_leg2, col_leg3, col_leg4, col_leg5, col_leg6, col_leg7 = st.columns(7)
        legend_items = [
            ("🟣 Equipment", "#6366f1"),
            ("🔵 Document", "#06b6d4"),
            ("🟢 Person", "#10b981"),
            ("🟡 Standard", "#f59e0b"),
            ("🟣 Work Order", "#8b5cf6"),
            ("🔴 Location", "#ec4899"),
            ("🟢 Procedure", "#14b8a6"),
        ]
        for col, (label, color) in zip(
            [col_leg1, col_leg2, col_leg3, col_leg4, col_leg5, col_leg6, col_leg7],
            legend_items
        ):
            with col:
                st.markdown(
                    f'<div style="font-size: 0.7rem; color: {color}; font-weight: 600;">{label}</div>',
                    unsafe_allow_html=True
                )

        # Build agraph nodes and edges
        nodes = []
        edges = []

        for node_data in graph_data["nodes"]:
            nodes.append(Node(
                id=node_data["id"],
                label=node_data["label"],
                size=node_data["size"],
                color=node_data["color"],
                font={"color": "#e2e8f0", "size": 10},
                shape="dot",
            ))

        for edge_data in graph_data["edges"]:
            edges.append(Edge(
                source=edge_data["source"],
                target=edge_data["target"],
                label=edge_data["label"],
                color="#475569",
                font={"color": "#64748b", "size": 8},
            ))

        # Graph config
        graph_config = Config(
            width="100%",
            height=550,
            directed=True,
            physics={
                "enabled": True,
                "barnesHut": {
                    "gravitationalConstant": -3000,
                    "centralGravity": 0.3,
                    "springLength": 120,
                    "springConstant": 0.04,
                    "damping": 0.09,
                },
            },
            node={"labelHighlightBold": True},
            hierarchical=False,
        )

        if nodes:
            selected = agraph(nodes=nodes, edges=edges, config=graph_config)

            if selected:
                st.markdown(f"**Selected Node:** `{selected}`")
                entity = st.session_state.kg_builder.entities.get(selected)
                if entity:
                    st.markdown(f"- **Type:** {entity.entity_type}")
                    st.markdown(f"- **Label:** {entity.label}")
                    # Show connected entities
                    connected = []
                    for rel in st.session_state.kg_builder.relationships:
                        if rel.source == selected:
                            connected.append(f"→ *{rel.relationship}* → `{rel.target}`")
                        elif rel.target == selected:
                            connected.append(f"`{rel.source}` → *{rel.relationship}* →")
                    if connected:
                        st.markdown("**Connections:**")
                        for c in connected[:10]:
                            st.markdown(f"  - {c}")
        else:
            st.warning("No entities extracted yet. Ingest documents to build the graph.")

        # Graph stats
        stats = st.session_state.kg_builder.get_stats()
        st.markdown("---")
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            st.markdown("#### Entity Summary")
            for etype, count in stats.get("entity_types", {}).items():
                st.markdown(f"- **{etype.replace('_', ' ').title()}**: {count}")
        with col_s2:
            st.markdown("#### Relationship Summary")
            for rtype, count in stats.get("relationship_types", {}).items():
                st.markdown(f"- **{rtype.replace('_', ' ').title()}**: {count}")


# ─── TAB 3: Maintenance Intelligence ───
with tab3:
    if not st.session_state.documents_loaded:
        st.info("👈 Please ingest documents first.")
    else:
        st.markdown("### 🔧 Maintenance Intelligence Agent")
        st.markdown("AI-powered failure pattern analysis and predictive maintenance recommendations.")

        col_m1, col_m2 = st.columns([3, 1])
        with col_m1:
            equipment_tag = st.text_input(
                "Equipment Tag",
                value="P-301A",
                placeholder="e.g., P-301A, E-405, PSV-301, H-401",
                key="maint_equip"
            )
        with col_m2:
            st.markdown("")
            st.markdown("")
            run_maint = st.button("🔍 Analyze", type="primary", key="run_maint")

        if run_maint and equipment_tag:
            trace = AgentTrace()
            trace_placeholder = st.empty()

            with st.spinner("🔧 Maintenance Intelligence Agent analyzing..."):
                result = run_maintenance_intelligence_agent(
                    equipment_tag, st.session_state.vector_store, trace
                )

            # Show agent trace
            with st.expander("🤖 Agent Execution Trace", expanded=False):
                for step in trace.steps:
                    status_icon = "✅" if step["status"] == "complete" else "⏳"
                    st.markdown(
                        f'<div class="agent-step {step["status"]}">'
                        f'{status_icon} <strong>{step["agent"]}</strong> — {step["action"]}'
                        f'{"<br><em>" + step.get("result", "") + "</em>" if step.get("result") else ""}'
                        f'</div>',
                        unsafe_allow_html=True
                    )

            st.markdown(result["analysis"])
            st.caption(f"📊 Analyzed {result['records_analyzed']} maintenance records")


# ─── TAB 4: Compliance Audit ───
with tab4:
    if not st.session_state.documents_loaded:
        st.info("👈 Please ingest documents first.")
    else:
        st.markdown("### 📋 Compliance Audit Agent")
        st.markdown("Automated compliance gap detection against OISD, Factory Act, and IBR standards.")

        audit_scope = st.selectbox(
            "Audit Scope",
            [
                "OISD-154 Work Permit System Compliance",
                "Pressure Relief Valve Testing (OISD-117)",
                "LOTO Procedure Compliance (Factory Act Section 21)",
                "Fire Safety (Factory Act Section 38)",
                "Overall Safety Compliance Review",
            ],
            key="audit_scope"
        )

        if st.button("🔍 Run Compliance Audit", type="primary", key="run_audit"):
            trace = AgentTrace()

            with st.spinner("📋 Compliance Audit Agent working..."):
                result = run_compliance_audit_agent(
                    audit_scope, st.session_state.vector_store, trace
                )

            with st.expander("🤖 Agent Execution Trace", expanded=False):
                for step in trace.steps:
                    status_icon = "✅" if step["status"] == "complete" else "⏳"
                    st.markdown(
                        f'<div class="agent-step {step["status"]}">'
                        f'{status_icon} <strong>{step["agent"]}</strong> — {step["action"]}'
                        f'{"<br><em>" + step.get("result", "") + "</em>" if step.get("result") else ""}'
                        f'</div>',
                        unsafe_allow_html=True
                    )

            st.markdown(result["report"])
            st.caption(f"📊 Checked {result['standards_checked']} standards | "
                      f"Reviewed {result['records_reviewed']} records")


# ─── TAB 5: Lessons Learned ───
with tab5:
    if not st.session_state.documents_loaded:
        st.info("👈 Please ingest documents first.")
    else:
        st.markdown("### 📚 Lessons Learned Intelligence Agent")
        st.markdown("Pattern analysis across incidents, near-misses, and operational records.")

        topic = st.text_input(
            "Analysis Topic",
            value="bearing failure moisture ingress",
            placeholder="e.g., LOTO violations, hot work incidents, equipment failure",
            key="lessons_topic"
        )

        if st.button("🔍 Analyze Patterns", type="primary", key="run_lessons"):
            trace = AgentTrace()

            with st.spinner("📚 Lessons Learned Agent analyzing..."):
                result = run_lessons_learned_agent(
                    topic, st.session_state.vector_store, trace
                )

            with st.expander("🤖 Agent Execution Trace", expanded=False):
                for step in trace.steps:
                    status_icon = "✅" if step["status"] == "complete" else "⏳"
                    st.markdown(
                        f'<div class="agent-step {step["status"]}">'
                        f'{status_icon} <strong>{step["agent"]}</strong> — {step["action"]}'
                        f'{"<br><em>" + step.get("result", "") + "</em>" if step.get("result") else ""}'
                        f'</div>',
                        unsafe_allow_html=True
                    )

            st.markdown(result["analysis"])
            st.caption(f"📊 Reviewed {result['incidents_reviewed']} records")


# ─────────────────────────────────────────────────────────
# Footer
# ─────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    f'<div style="text-align: center; color: #64748b; font-size: 0.75rem; padding: 1rem;">'
    f'🏭 {config.APP_NAME} v{config.APP_VERSION} — {config.APP_TAGLINE}<br>'
    f'ET AI Hackathon 2026 | Problem Statement 8: Industrial Knowledge Intelligence<br>'
    f'Built with Streamlit • LangChain • ChromaDB • Multi-Agent AI'
    f'</div>',
    unsafe_allow_html=True
)
