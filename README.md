<div align="center">
  <img src="https://img.shields.io/badge/IntelliPlant_AI-Enterprise_Edition-06b6d4?style=for-the-badge&logo=googlecloud&logoColor=white" alt="IntelliPlant AI">
  <h1>IntelliPlant AI: Unified Asset & Operations Brain</h1>
  <p><strong>The Zero-UI, AI-Native Knowledge Graph for Heavy Industry, Powered by LangGraph</strong></p>
</div>

---

## 🏭 The Industrial Knowledge Cliff is Here. We Catch It.

By 2030, over 40% of the world's most experienced heavy-industry engineers will retire. They are taking decades of undocumented tribal knowledge with them. 

**IntelliPlant AI** is an enterprise-grade, Multi-Agent RAG platform designed to instantly digitize, index, and proactively serve industrial knowledge to frontline workers without disrupting their existing workflows.

### 🌟 Project Status: Fully Functional
The platform leverages a **True Multi-Agent LangGraph Architecture** to execute cyclic reasoning. 

- ✅ **API Backend (`api_server.py`):** Fully operational FastAPI Gateway running the LangGraph logic natively.
- ✅ **Knowledge Pipeline (`rag_engine.py`):** Live automatic ingestion pipeline. Load any OEM manual or incident report into `data/sample_documents` and it handles text chunking and vector embedding via ChromaDB.
- ✅ **V2 Dashboard (`v2_ui`):** Beautiful premium frontend dashboard interacting dynamically via JavaScript to the FastAPI Python server.
- ✅ **Streamlit Copilot (`app.py`):** Python-native development dashboard showcasing agent traces and knowledge graphs.
- ✅ **Overlay Client (`overlay_app.py`):** Legacy Desktop cross-compatibility wrapper.

---

## 🚀 True Multi-Agent LangGraph Orchestration

Our `agents.py` is entirely powered by **LangGraph**, using deterministic `StateGraph` architectures rather than random single-shot LLM prompts. 

1. **Knowledge Query Graph `kq_graph`:** Classifies intent -> Retrieves vector data -> Synthesizes answers with perfect citations.
2. **Maintenance Intelligence `mi_graph`:** Analyzes equipment tags -> Queries historical failure data -> Predicts trajectory and root causes.
3. **Compliance Audit `ca_graph`:** Pulls strict OISD/Factory Act regulations -> Scans operational records -> Cross-references for safety compliance gaps.
4. **Lessons Learned `ll_graph`:** Analyzes incident reports -> Discovers systemic patterns.

---

## 🏗️ Technical Architecture Blueprint

```mermaid
graph TD;
    A[V2 Web Frontend] -->|REST API| B(FastAPI Gateway 8080)
    S[Streamlit Dashboard] --> B
    O[Legacy OS Overlay] --> B
    B --> D{LangGraph State Manager}
    D --> E[Knowledge Graph]
    D --> F[Maintenance Graph]
    D --> G[Compliance Graph]
    E --> H[(ChromaDB Vector Store)]
    H --> I[Google Gemini / OpenAI LLMs]
```

## ⚙️ Developer Guide: How to Run This Project

This project uses modern Python tools and requires a Virtual Environment. Follow these steps sequentially to guarantee a flawless boot:

### 1. Environment Setup

```bash
# Clone the repository
git clone <your-repo-link>
cd et_hackathon

# Setup virtual environment
python -m venv venv
.\venv\Scripts\activate  # Windows
source venv/bin/activate # Mac/Linux

# Install all dependencies (Including LangGraph)
pip install -r requirements.txt
```

### 2. Configure API Keys
Create a `.env` file in the root directory (you can copy `.env.example`).
```env
LLM_PROVIDER=gemini # or openai
GOOGLE_API_KEY=your_key_here
```

### 3. Run the Vector Ingesion Pipeline
Before you can query anything, the data (`.txt` and `.pdf` files in `data/sample_documents`) must be chunked and committed to the ChromaDB vector store.
```bash
python rag_engine.py --ingest
```

### 4. Boot the Servers

**Option A: The Production V2 Dashboard (Recommended)**
*Requires FastAPI. It boots the API and hosts the `v2_ui` HTML files on port 8080.*
```bash
python api_server.py
# Access via: http://localhost:8080/
# Test functionality via the Maintenance Intelligence tab.
```

**Option B: The Developer Streamlit Copilot**
*Great for debugging LangGraph agent traces or visualizing the node relationships.*
```bash
streamlit run app.py
# Access via: http://localhost:8501/
```

**Option C: The Legacy OS Overlay Client**
*Requires `api_server.py` to be running first!*
```bash
python overlay_app.py
```

---

### ⚠️ Troubleshooting common issues
- **`ModuleNotFoundError: No module named 'langgraph'`**: Ensure you have activated your virtual environment before running pip installs. `pip install langgraph` must exist inside your `venv`.
- **`Errno 10048] address already in use`**: If you see this when booting `api_server.py`, another process is already occupying port 8080. Kill that terminal/process, and run `python api_server.py` again.

</div>
