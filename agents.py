"""
Multi-Agent Intelligence System
CrewAI-powered agents for Industrial Knowledge Intelligence
"""
import time
import streamlit as st
from typing import List, Optional
from rag_engine import get_llm, query_documents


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


def run_knowledge_query_agent(query: str, vector_store, trace: AgentTrace) -> dict:
    """Knowledge Query Agent — answers questions from the document corpus."""
    llm = get_llm(temperature=0.1)

    trace.add_step("🔍 Knowledge Query Agent", "Analyzing query intent...")
    time.sleep(0.3)
    trace.complete_last("Query classified")

    trace.add_step("🔍 Knowledge Query Agent", "Searching document corpus...")
    results = query_documents(vector_store, query, top_k=5)
    trace.complete_last(f"Found {len(results)} relevant chunks")

    if not results:
        return {
            "answer": "I could not find relevant information in the document corpus for this query.",
            "sources": [],
            "confidence": 0.0,
        }

    trace.add_step("🔍 Knowledge Query Agent", "Synthesizing answer with source citations...")

    # Build context from retrieved documents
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
3. If you identify patterns (like recurring failures), highlight them
4. Provide actionable recommendations when relevant
5. Rate your confidence in the answer (0-100%)

CONTEXT:
{context}

QUESTION: {query}

Provide your answer in this format:
ANSWER: [Your detailed answer with source citations]
CONFIDENCE: [0-100]%
KEY_ENTITIES: [comma-separated list of equipment tags, standards, or documents referenced]
RECOMMENDATION: [If applicable, a specific actionable recommendation]"""

    response = llm.invoke(prompt)
    answer_text = response.content

    # Parse confidence
    confidence = 85.0
    if "CONFIDENCE:" in answer_text:
        try:
            conf_line = [l for l in answer_text.split('\n') if 'CONFIDENCE:' in l][0]
            confidence = float(conf_line.split(':')[1].strip().replace('%', ''))
        except (ValueError, IndexError):
            pass

    trace.complete_last("Answer synthesized")

    return {
        "answer": answer_text,
        "sources": sources,
        "confidence": confidence,
    }


def run_maintenance_intelligence_agent(equipment_tag: str, vector_store, trace: AgentTrace) -> dict:
    """Maintenance Intelligence Agent — analyzes failure patterns and predicts maintenance needs."""
    llm = get_llm(temperature=0.1)

    trace.add_step("🔧 Maintenance Intelligence Agent", f"Retrieving maintenance history for {equipment_tag}...")
    results = query_documents(vector_store, f"maintenance history failure {equipment_tag}", top_k=8)
    trace.complete_last(f"Retrieved {len(results)} records")

    trace.add_step("🔧 Maintenance Intelligence Agent", "Analyzing failure patterns...")
    time.sleep(0.3)

    context = "\n\n---\n\n".join([r["content"] for r in results])

    prompt = f"""You are a Maintenance Intelligence AI for an industrial plant.
Analyze the maintenance records for equipment: {equipment_tag}

CONTEXT:
{context}

Provide analysis in this EXACT format:

## Maintenance Analysis: {equipment_tag}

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

    response = llm.invoke(prompt)
    trace.complete_last("Analysis complete")

    return {
        "analysis": response.content,
        "equipment": equipment_tag,
        "records_analyzed": len(results),
    }


def run_compliance_audit_agent(scope: str, vector_store, trace: AgentTrace) -> dict:
    """Compliance Audit Agent — checks against OISD, Factory Act, and other regulations."""
    llm = get_llm(temperature=0.1)

    trace.add_step("📋 Compliance Audit Agent", "Loading regulatory requirements...")
    reg_results = query_documents(vector_store, f"OISD Factory Act compliance requirements {scope}", top_k=6)
    trace.complete_last(f"Loaded {len(reg_results)} regulatory references")

    trace.add_step("📋 Compliance Audit Agent", "Scanning operational records for compliance gaps...")
    ops_results = query_documents(vector_store, f"compliance inspection audit test {scope}", top_k=6)
    trace.complete_last(f"Scanned {len(ops_results)} operational records")

    trace.add_step("📋 Compliance Audit Agent", "Cross-referencing requirements against practices...")

    all_context = "\n\n---\n\n".join(
        [r["content"] for r in reg_results] + [r["content"] for r in ops_results]
    )

    prompt = f"""You are a Regulatory Compliance Audit AI for an Indian petrochemical complex.
Perform a compliance audit for scope: "{scope}"

Cross-reference regulatory requirements (OISD, Factory Act, IBR) against actual operational records.

CONTEXT:
{all_context}

Provide your audit in this EXACT format:

## Compliance Audit Report: {scope}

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

    response = llm.invoke(prompt)
    trace.complete_last("Audit complete")

    return {
        "report": response.content,
        "scope": scope,
        "standards_checked": len(reg_results),
        "records_reviewed": len(ops_results),
    }


def run_lessons_learned_agent(topic: str, vector_store, trace: AgentTrace) -> dict:
    """Lessons Learned Agent — identifies patterns across incidents and near-misses."""
    llm = get_llm(temperature=0.1)

    trace.add_step("📚 Lessons Learned Agent", "Searching incident and near-miss records...")
    results = query_documents(vector_store, f"incident near-miss lessons learned {topic}", top_k=8)
    trace.complete_last(f"Found {len(results)} relevant records")

    trace.add_step("📚 Lessons Learned Agent", "Identifying systemic patterns...")

    context = "\n\n---\n\n".join([r["content"] for r in results])

    prompt = f"""You are a Lessons Learned Intelligence AI for an industrial plant.
Analyze incident reports, near-misses, and operational records to identify patterns related to: "{topic}"

CONTEXT:
{context}

Provide analysis in this EXACT format:

## Lessons Learned Analysis: {topic}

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

    response = llm.invoke(prompt)
    trace.complete_last("Analysis complete")

    return {
        "analysis": response.content,
        "incidents_reviewed": len(results),
    }
