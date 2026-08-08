import os
from typing import List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from agent_graph import build_graph, AnswerResponse, Agentstate

app = FastAPI(
    title="Zepto Support Assistant",
    description="This is a support assistant for Zepto. It can answer questions about Zepto policies and general questions."
)
graph_app=build_graph()
class AskRequest(BaseModel):
    query: str = Field(..., description="The question to ask the support assistant.")
@app.post("/ask", response_model=AnswerResponse)
def ask_question(request: AskRequest):
    try:
        initial_state: Agentstate = {
            "query": request.query,
            "intent": "",
            "retrieved_chunks": [],
            "retrieved_sources": [],
            "answer": "",
            "confidence": "",
        }
        result = graph_app.invoke(initial_state)
        response_model = AnswerResponse(
            answer=result.get("answer", ""),
            sources=result.get("retrieved_sources", []),
            confidence=float(result.get("confidence", 0.0)),
        )
        return response_model
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)