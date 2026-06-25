from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import rag_engine
from agents import run_knowledge_query_agent, run_maintenance_intelligence_agent, run_lessons_learned_agent, run_compliance_audit_agent, AgentTrace

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load vector store globally
vs = None
try:
    vs = rag_engine.load_vector_store()
except Exception as e:
    print(f"No vector store found on boot: {e}")

class ChatRequest(BaseModel):
    query: str

class MaintenanceRequest(BaseModel):
    equipment_tag: str

class LessonsRequest(BaseModel):
    topic: str

@app.post("/api/chat")
async def chat(request: ChatRequest):
    global vs
    if not vs:
        vs = rag_engine.ingest_pipeline() # Auto ingest
        
    trace = AgentTrace()
    result = run_knowledge_query_agent(request.query, vs, trace)
    
    sources = []
    for s in result.get("sources", []):
        sources.append(s.get("file", "Unknown"))
        
    return {
        "response": result.get("answer", "I couldn't process this request."),
        "confidence": result.get("confidence", 85.0),
        "sources": list(set(sources))
    }

@app.post("/api/maintenance")
async def maintenance(request: MaintenanceRequest):
    global vs
    if not vs:
        vs = rag_engine.ingest_pipeline()
    
    trace = AgentTrace()
    result = run_maintenance_intelligence_agent(request.equipment_tag, vs, trace)
    return {
        "analysis": result.get("analysis", ""),
        "records_analyzed": result.get("records_analyzed", 0)
    }

@app.post("/api/lessons")
async def lessons(request: LessonsRequest):
    global vs
    if not vs:
        vs = rag_engine.ingest_pipeline()
        
    trace = AgentTrace()
    result = run_lessons_learned_agent(request.topic, vs, trace)
    return {
        "analysis": result.get("analysis", ""),
        "incidents_reviewed": result.get("incidents_reviewed", 0)
    }

# Mount static HTML files
app.mount("/", StaticFiles(directory="v2_ui", html=True), name="ui")

if __name__ == "__main__":
    import uvicorn
    print("Starting IntelliPlant AI Backend...")
    uvicorn.run(app, host="0.0.0.0", port=8080)
