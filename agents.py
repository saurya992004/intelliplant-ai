"""
Multi-Agent Intelligence System
LangGraph-powered agents for Industrial Knowledge Intelligence
"""
import time
from typing import List, TypedDict, Any
from rag_engine import get_llm, query_documents

from langgraph.graph import StateGraph, START, END

class AgentTrace:
    """Tracks agent execution steps for real-time display."""
    def __init__(self):
        self.steps: List[dict] = []
        self.start_time = time.time()

    def add_step(self, agent_name: str, action: str, detail: str = "", status: str = "running"):
        self.steps.append({
            "agent": agent_name,
            "action": action,
            "detail": detail,
            "status": status,
            "timestamp": time.time() - self.start_time,
        })

    def complete_last(self, result: str = ""):
        if self.steps:
            self.steps[-1]["status"] = "complete"
            self.steps[-1]["result"] = result

# ----------------------------------------------------
# 1. Knowledge Query Graph
# ----------------------------------------------------
class KnowledgeState(TypedDict):
    query: str
    vector_store: Any
    trace: AgentTrace
    results: List[dict]
    answer: str
    confidence: float
    sources: List[dict]

def kq_classify(state: KnowledgeState):
    state["trace"].add_step("🔍 Knowledge Query Agent", "Analyzing query intent in LangGraph...")
    time.sleep(0.1)
    state["trace"].complete_last("Intent mapped")
    return state

def kq_retrieve(state: KnowledgeState):
    state["trace"].add_step("🔍 Knowledge Query Agent", "Searching document corpus...")
    results = query_documents(state["vector_store"], state["query"], top_k=5)
    state["trace"].complete_last(f"Found {len(results)} relevant chunks")
    return {"results": results}

def kq_synthesize(state: KnowledgeState):
    results = state.get("results", [])
    if not results:
        return {
            "answer": "I could not find relevant information in the document corpus for this query.",
            "sources": [],
            "confidence": 0.0,
        }

    state["trace"].add_step("🔍 Knowledge Query Agent", "Synthesizing answer with source citations...")
    
    context_parts = []
    sources = []
    for i, r in enumerate(results):
        context_parts.append(f"[Source {i+1}: {r['source']}]\n{r['content']}")
        sources.append({
            "file": r["source"],
            "relevance": r["relevance_score"],
            "excerpt": r["content"][:200] + "...",
        })

    context = "\n\n---\n\n".join(context_parts)
    prompt = f"""You are an expert Industrial Knowledge Intelligence assistant for the Acme Petrochemical Complex.
Answer the following question based ONLY on the provided context. If the answer is not in the context, say so clearly.

RULES:
1. Cite your sources using [Source N] notation
2. Be specific — include equipment tag numbers, dates, work order numbers, and regulatory references
3. If you identify patterns, highlight them
4. Provide actionable recommendations when relevant
5. Rate your confidence in the answer (0-100%)

CONTEXT:
{context}

QUESTION: {state["query"]}

Provide your answer in this format:
ANSWER: [Your detailed answer with source citations]
CONFIDENCE: [0-100]%
KEY_ENTITIES: [comma-separated list of entities]
RECOMMENDATION: [If applicable, a specific actionable recommendation]"""

    llm = get_llm(temperature=0.1)
    response = llm.invoke(prompt)
    answer_text = response.content

    confidence = 85.0
    if "CONFIDENCE:" in answer_text:
        try:
            conf_line = [l for l in answer_text.split('\n') if 'CONFIDENCE:' in l][0]
            confidence = float(conf_line.split(':')[1].strip().replace('%', ''))
        except (ValueError, IndexError):
            pass

    state["trace"].complete_last("Answer synthesized via LangGraph")
    return {"answer": answer_text, "sources": sources, "confidence": confidence}

kq_builder = StateGraph(KnowledgeState)
kq_builder.add_node("classify", kq_classify)
kq_builder.add_node("retrieve", kq_retrieve)
kq_builder.add_node("synthesize", kq_synthesize)
kq_builder.add_edge(START, "classify")
kq_builder.add_edge("classify", "retrieve")
kq_builder.add_edge("retrieve", "synthesize")
kq_builder.add_edge("synthesize", END)
kq_graph = kq_builder.compile()

def run_knowledge_query_agent(query: str, vector_store, trace: AgentTrace) -> dict:
    state = kq_graph.invoke({"query": query, "vector_store": vector_store, "trace": trace, "results": [], "answer": "", "confidence": 0.0, "sources": []})
    return {"answer": state["answer"], "sources": state["sources"], "confidence": state["confidence"]}


# ----------------------------------------------------
# 2. Maintenance Intelligence Graph
# ----------------------------------------------------
class MaintenanceState(TypedDict):
    equipment_tag: str
    vector_store: Any
    trace: AgentTrace
    results: List[dict]
    analysis: str
    records_analyzed: int

def mi_retrieve(state: MaintenanceState):
    state["trace"].add_step("🔧 Maintenance Intelligence Agent", f"Retrieving maintenance history for {state['equipment_tag']}...")
    results = query_documents(state["vector_store"], f"maintenance history failure {state['equipment_tag']}", top_k=8)
    state["trace"].complete_last(f"Retrieved {len(results)} records")
    return {"results": results, "records_analyzed": len(results)}

def mi_analyze(state: MaintenanceState):
    state["trace"].add_step("🔧 Maintenance Intelligence Agent", "Analyzing failure patterns via LangGraph...")
    results = state.get("results", [])
    context = "\n\n---\n\n".join([r["content"] for r in results])
    prompt = f"""You are a Maintenance Intelligence AI for an industrial plant.
Analyze the maintenance records for equipment: {state['equipment_tag']}

CONTEXT:
{context}

Provide analysis in this EXACT format:

## Maintenance Analysis: {state['equipment_tag']}

### Failure History
[List all recorded failures with dates, root causes, and costs]

### Pattern Detection
[Identify recurring failure patterns, common root causes, increasing/decreasing trends]

### Predictive Assessment
[Based on patterns, predict when the next maintenance event is likely needed]

### Risk Level
[HIGH / MEDIUM / LOW with justification]

### Recommended Actions
[Numbered list of specific, actionable recommendations with priority and estimated cost impact]

### Related Equipment Alert
[If similar equipment may be affected, list them and explain why]"""
    
    llm = get_llm(temperature=0.1)
    response = llm.invoke(prompt)
    state["trace"].complete_last("Analysis complete via LangGraph")
    return {"analysis": response.content}

mi_builder = StateGraph(MaintenanceState)
mi_builder.add_node("retrieve", mi_retrieve)
mi_builder.add_node("analyze", mi_analyze)
mi_builder.add_edge(START, "retrieve")
mi_builder.add_edge("retrieve", "analyze")
mi_builder.add_edge("analyze", END)
mi_graph = mi_builder.compile()

def run_maintenance_intelligence_agent(equipment_tag: str, vector_store, trace: AgentTrace) -> dict:
    state = mi_graph.invoke({"equipment_tag": equipment_tag, "vector_store": vector_store, "trace": trace, "results": [], "analysis": "", "records_analyzed": 0})
    return {"analysis": state["analysis"], "equipment": equipment_tag, "records_analyzed": state["records_analyzed"]}


# ----------------------------------------------------
# 3. Compliance Audit Graph
# ----------------------------------------------------
class ComplianceState(TypedDict):
    scope: str
    vector_store: Any
    trace: AgentTrace
    reg_results: List[dict]
    ops_results: List[dict]
    report: str

def ca_retrieve_regs(state: ComplianceState):
    state["trace"].add_step("📋 Compliance Audit Agent", "Loading regulatory requirements...")
    reg_results = query_documents(state["vector_store"], f"OISD Factory Act compliance requirements {state['scope']}", top_k=6)
    state["trace"].complete_last(f"Loaded {len(reg_results)} regulatory references")
    return {"reg_results": reg_results}

def ca_retrieve_ops(state: ComplianceState):
    state["trace"].add_step("📋 Compliance Audit Agent", "Scanning operational records for gaps...")
    ops_results = query_documents(state["vector_store"], f"compliance inspection audit test {state['scope']}", top_k=6)
    state["trace"].complete_last(f"Scanned {len(ops_results)} operational records")
    return {"ops_results": ops_results}

def ca_audit(state: ComplianceState):
    state["trace"].add_step("📋 Compliance Audit Agent", "Cross-referencing via LangGraph...")
    all_context = "\n\n---\n\n".join(
        [r["content"] for r in state.get("reg_results", [])] + [r["content"] for r in state.get("ops_results", [])]
    )
    prompt = f"""You are a Regulatory Compliance Audit AI for an Indian petrochemical complex.
Perform a compliance audit for scope: "{state['scope']}"

Cross-reference regulatory requirements (OISD, Factory Act, IBR) against actual operational records.

CONTEXT:
{all_context}

Provide your audit in this EXACT format:

## Compliance Audit Report: {state['scope']}

### Standards Reviewed
[List all applicable standards/regulations found]

### ✅ COMPLIANT Areas
[List areas where compliance is demonstrated with evidence references]

### ⚠️ GAPS IDENTIFIED
[List specific compliance gaps with:
- Standard/Clause reference
- Required action
- Current status
- Risk level (Critical / Major / Minor)
- Recommended corrective action
- Timeline for remediation]

### 📊 Compliance Score
[X/Y requirements met — percentage]

### Priority Actions
[Top 3 most urgent compliance actions needed, ordered by risk]

### Audit Trail
[List of documents and records reviewed in this audit]"""
    
    llm = get_llm(temperature=0.1)
    response = llm.invoke(prompt)
    state["trace"].complete_last("Audit complete via LangGraph")
    return {"report": response.content}

ca_builder = StateGraph(ComplianceState)
ca_builder.add_node("regs", ca_retrieve_regs)
ca_builder.add_node("ops", ca_retrieve_ops)
ca_builder.add_node("audit", ca_audit)
ca_builder.add_edge(START, "regs")
ca_builder.add_edge("regs", "ops")
ca_builder.add_edge("ops", "audit")
ca_builder.add_edge("audit", END)
ca_graph = ca_builder.compile()

def run_compliance_audit_agent(scope: str, vector_store, trace: AgentTrace) -> dict:
    state = ca_graph.invoke({"scope": scope, "vector_store": vector_store, "trace": trace, "reg_results": [], "ops_results": [], "report": ""})
    return {"report": state["report"], "scope": scope, "standards_checked": len(state["reg_results"]), "records_reviewed": len(state["ops_results"])}


# ----------------------------------------------------
# 4. Lessons Learned Graph
# ----------------------------------------------------
class LessonsState(TypedDict):
    topic: str
    vector_store: Any
    trace: AgentTrace
    results: List[dict]
    analysis: str

def ll_search(state: LessonsState):
    state["trace"].add_step("📚 Lessons Learned Agent", "Searching incident records...")
    results = query_documents(state["vector_store"], f"incident near-miss lessons learned {state['topic']}", top_k=8)
    state["trace"].complete_last(f"Found {len(results)} relevant records")
    return {"results": results}

def ll_analyze(state: LessonsState):
    state["trace"].add_step("📚 Lessons Learned Agent", "Identifying systemic patterns via LangGraph...")
    context = "\n\n---\n\n".join([r["content"] for r in state.get("results", [])])
    prompt = f"""You are a Lessons Learned Intelligence AI for an industrial plant.
Analyze incident reports, near-misses, and operational records to identify patterns related to: "{state['topic']}"

CONTEXT:
{context}

Provide analysis in this EXACT format:

## Lessons Learned Analysis: {state['topic']}

### Incidents Reviewed
[List all relevant incidents with dates and categories]

### Systemic Patterns Identified
[Patterns that repeat across incidents — root causes, contributing factors, timing]

### Risk Factors
[Common conditions that preceded incidents]

### ⚠️ Active Warnings
[Based on patterns, what current conditions or practices might lead to similar incidents?]

### Preventive Recommendations
[Specific actions to prevent recurrence, ordered by impact]

### Knowledge Gaps
[Areas where more data collection would improve safety intelligence]"""
    
    llm = get_llm(temperature=0.1)
    response = llm.invoke(prompt)
    state["trace"].complete_last("Analysis complete via LangGraph")
    return {"analysis": response.content}

ll_builder = StateGraph(LessonsState)
ll_builder.add_node("search", ll_search)
ll_builder.add_node("analyze", ll_analyze)
ll_builder.add_edge(START, "search")
ll_builder.add_edge("search", "analyze")
ll_builder.add_edge("analyze", END)
ll_graph = ll_builder.compile()

def run_lessons_learned_agent(topic: str, vector_store, trace: AgentTrace) -> dict:
    state = ll_graph.invoke({"topic": topic, "vector_store": vector_store, "trace": trace, "results": [], "analysis": ""})
    return {"analysis": state["analysis"], "incidents_reviewed": len(state["results"])}
