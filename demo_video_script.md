# 🎥 IntelliPlant AI: 3-4 Minute Demo Video Script

**Preparation Before Recording:**
1. Open your screen recorder (e.g., OBS, Loom, or Windows Game Bar).
2. Open your browser to `http://localhost:8080/index.html`. 
3. Make sure the browser is in Full Screen mode (F11) to make the UI look immersive.
4. Have a fake "query" ready to type: *"What is the root cause of failures for Pump P-301A?"*

---

### [0:00 - 0:45] The Hook & The Problem
*(Camera on you, or screen recording showing the title slide of your repo)*

**You:** "Hello judges, I'm Saurya, and I am tackling Problem Statement #8: AI for Industrial Knowledge Intelligence. 

Right now, heavy industry is facing a massive 'Knowledge Cliff'. 40% of the most experienced engineers will retire by 2030, taking decades of tribal knowledge with them. The remaining engineers are overwhelmed by scattered PDFs, siloed SAP data, and severe software fatigue. They don't have time to learn a new dashboard.

To solve this, we didn't just build a chatbot. We built **IntelliPlant AI**, an enterprise-grade, Multi-Agent 'Asset Brain' with a Zero-UI philosophy."

### [0:45 - 1:45] Demo Part 1: The Copilot & Multi-Agent RAG
*(Screen recording switches to: `http://localhost:8080/index.html` - Knowledge Copilot tab)*

**You:** "This is the IntelliPlant Manager's Command Center. The interface uses a dark, high-contrast aesthetic specifically designed for high-glare industrial environments.

If I'm an engineer trying to diagnose an issue, I don't need to read 50 manuals. I just ask the Copilot."

*(Action: Type into the chat box: `What is the root cause of failures for Pump P-301A?` and hit Enter.)*

**You:** "Notice the Agent Execution Trace on the right side. Our platform doesn't just use one LLM. It uses a LangChain Multi-Agent orchestrator. You can see it routing the query to the Telemetry Agent to fetch sensor data, while the Knowledge Agent simultaneously scans historical incident reports.

*(Wait for the AI response to appear)*

And there is the answer. It gives me a deterministic root cause—bearing seizure due to lubrication starvation—with an 89% confidence score, and explicitly cites the source documents so I never have to worry about AI hallucinations."

### [1:45 - 2:30] Demo Part 2: The 3D Knowledge Graph
*(Action: Click the 'Knowledge Graph' tab on the left sidebar to navigate to `graph.html`)*

**You:** "But reading text isn't enough for complex asset networks. We take all that unstructured manual data and automatically convert it into an interactive 3D Knowledge Graph. 

What you are looking at is a digital twin of our facility's documentation. The glowing cyan nodes are Equipment, amber is Work Orders. If an engineer clicks on Pump P-301A, the Entity Inspector on the right instantly pulls up all connected maintenance logs, vendor specs, and live health metrics. It turns 10,000 pages of text into a visual, navigable map."

### [2:30 - 3:15] Demo Part 3: Predictive Maintenance
*(Action: Click the 'Maintenance Intelligence' tab on the left sidebar to navigate to `maintenance.html`)*

**You:** "Finally, true intelligence is proactive, not reactive. 

*(Point cursor at the timeline at the top)*
Our Telemetry Agent constantly monitors historian data. Here, it has cross-referenced a recent vibration anomaly with past manual logs to predict a bearing failure in exactly 14 days. 

*(Point to the Amber warning cards)*
It instantly flags the failure probability at 92% and provides an actionable recommendation to upgrade the bearing isolator—days before the machine actually breaks down, saving the plant hundreds of thousands of dollars in unplanned downtime."

### [3:15 - 3:45] Architecture & Outro
*(Action: Pull up the Architecture diagram from the README.md on GitHub, or just talk to the camera)*

**You:** "Under the hood, this entire platform is powered by a blazing-fast FastAPI backend, ChromaDB vector stores, and an air-gapped ready architecture that ensures zero data exfiltration for highly secure industrial sites.

We aren't just summarizing manuals; we are providing a unified, predictive brain for the entire factory. Thank you."
