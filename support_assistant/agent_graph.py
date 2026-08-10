import os
from typing import List, TypedDict, Any, Literal
import chromadb
from chromadb.utils import embedding_functions
from langgraph.graph import END, StateGraph
from pydantic import BaseModel, Field, ValidationError
import json

try:
    from groq import Groq
except ImportError:
    Groq = None

persist_dir="chroma_db"
collection_name="zepto_policy_docs"
model_name="all-MiniLM-L6-v2"

policy_KEYWORDS =["delivery", "return", "refund", "membership",
    "tracking", "cancel", "gift card", "support hours"]

class Agentstate(TypedDict):
    query: str
    intent: str
    retrieved_chunks: List[str]
    retrieved_sources: List[str]
    answer: str
    confidence: str
class AnswerResponse(BaseModel): 
    answer: str = Field(description="The answer to the user's query.")   
    sources: List[str] = Field(default_factory=list, description="List of source document IDs used to generate the answer.")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score between 0.0 and 1.0 reflecting how well the context covers the question.")
def classify_intent(state: Agentstate) -> Agentstate:
    mock_mode = os.getenv("MOCK_LLM", '1') != '0'
    query = state["query"]
    if mock_mode:
        query_lower = query.lower()
        intent = "policy_question" if any(keyword in query_lower for keyword in policy_KEYWORDS) else "general_question"
    else:
        if Groq is None:
            raise ImportError("Groq is not installed. Please install it to use the classify_intent function.")
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        prompt = (
            "Classify the following query into exactly one category: 'policy_question' "
            "(if related to delivery, returns, refunds, membership, tracking, cancellation, "
            "gift cards, or support hours) or 'general_question' (for anything else).\n"
            "Return ONLY the category name and nothing else.\n\n"
            f"Query: {query}"
        )
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.1-8b-instant",
            temperature=0.0,
        )
        classified_intent = response.choices[0].message.content.strip()
        intent = classified_intent if classified_intent in ["policy_question", "general_question"] else "general_question"

    return {**state, "intent": intent}
def generate_llm_json_with_retry(client,prompt:str, model:str, max_retries:int=3) -> Any:
    system_prompt=(
        "You MUST output valid JSON conforming strictly to this schema:\n"
        "{\n"
        '  "answer": "string",\n'
        '  "sources": ["doc_id1", "doc_id2"],\n'
        '  "confidence": 0.0 to 1.0\n'
        "}\n"
        "Do not wrap your output in markdown codeblocks or extra text."
    )
    current_prompt= prompt
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": current_prompt}
                ],
                model="llama-3.1-8b-instant",
                temperature=0.0,
                response_format={type: "json_object"}
            )

            llm_output = response.choices[0].message.content.strip()
            parsed_output = json.loads(llm_output)
            return parsed_output
        except (json.JSONDecodeError, ValidationError) as e:
            if attempt < max_retries -1: 
                current_prompt = (
                    f"The previous output was invalid JSON or did not conform to the schema. "
                    f"Please correct it and return valid JSON only.\n\n"
                    f"Previous output:\n{llm_output}"
                )
            else:
                raise ValueError(f"Failed to get valid JSON from LLM after {max_retries} attempts. Last error: {e}")

def retrieve_and_answer(state: Agentstate) -> Agentstate:
    mock_mode = os.getenv("MOCK_LLM", '1') != '0'
    query = state["query"]
    embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=model_name)

    client = chromadb.PersistentClient(path=persist_dir)
    collection = client.get_or_create_collection(
        name=collection_name,
        embedding_function=embedding_function,
        metadata={"hnsw:space": "cosine"},
    )
    results = collection.query(query_texts=[query], n_results=3)
    retrieved_chunks = [result for result in results['documents'][0]] if results.get('documents') else []
    retrieved_sources = [md.get('source') for md in results['metadatas'][0]] if results.get('metadatas') else []

    if mock_mode:
        top_snippet = retrieved_chunks[0][:200] if retrieved_chunks else "No relevant context found."
        response_obj = AnswerResponse(
            answer=f"Based on the retrieved context: {top_snippet}",
            sources=retrieved_sources,
            confidence=1.0 if retrieved_chunks else 0.0,
        )
    else:
        if Groq is None:
            raise ImportError("Groq is not installed. Please install it to use retrieve_and_answer.")
        client_groq = Groq(api_key=os.getenv("GROQ_API_KEY"))
        context_str = "\n".join(
            [f"[{src}]: {chunk}" for src, chunk in zip(retrieved_sources, retrieved_chunks)]
        )
        prompt = (
            f"You are Zepto's AI Support Assistant. Answer grounded ONLY in context.\n"
            f"CONTEXT:\n{context_str}\n\n"
            f"QUERY:\n{query}"
        )
        response_obj = AnswerResponse.parse_obj(
            generate_llm_json_with_retry(client_groq, prompt)
        )

    return {
        **state,
        "answer": response_obj.answer,
        "retrieved_chunks": retrieved_chunks,
        "retrieved_sources": retrieved_sources,
        "confidence": str(response_obj.confidence),
    }

def direct_answer(state: Agentstate) -> Agentstate:
    mock_mode= os.getenv("MOCK_LLM",'1')!='0' 
    query = state["query"]
    if mock_mode:
        response_obj = AnswerResponse(
            answer="I can only answer questions about Zepto policies right now.",
            sources=[],
            confidence=0.2,
        )
    else:
        if Groq is None:
            raise ImportError("Groq is not installed. Please install it to use direct_answer.")
        client_groq = Groq(api_key=os.getenv("GROQ_API_KEY"))
        prompt = "You are Zepto's AI Support Assistant. Answer the question concisely in max 2 sentences."
        response_obj = AnswerResponse.parse_obj(generate_llm_json_with_retry(client_groq, prompt))
    return {
        **state,
        "answer": response_obj.answer,
        "retrieved_chunks": [],
        "retrieved_sources": response_obj.sources,
        "confidence": str(response_obj.confidence),
    }

def route_intent(state: Agentstate) -> Literal["retrieve_and_answer", "direct_answer"]:
    intent = state["intent"]
    if intent == "policy_question":
        return "retrieve_and_answer"
    elif intent == "general_question":
        return "direct_answer"
def build_graph():
    workflow = StateGraph(state_schema= Agentstate)
    workflow.add_node("classify_intent", classify_intent)
    workflow.add_node("retrieve_and_answer", retrieve_and_answer)
    workflow.add_node("direct_answer", direct_answer)

    workflow.set_entry_point("classify_intent")

    workflow.add_conditional_edges(
        "classify_intent",
        route_intent,
        {
            "retrieve_and_answer": "retrieve_and_answer",
            "direct_answer": "direct_answer"
        }
    )

    workflow.add_edge("retrieve_and_answer", END)
    workflow.add_edge("direct_answer", END)

    # Make sure to return workflow.compile(), NOT workflow
    return workflow.compile()
if __name__ == "__main__":
    app = build_graph()

    input_state_policy = {
        "query": "What is the delivery fee for an order worth INR 100?",
        "intent": "",
        "retrieved_chunks": [],
        "retrieved_sources": [],
        "answer": "",
        "confidence": ""
    }

    # Call .invoke() to run the graph on input state
    result_policy = app.invoke(input_state_policy)

    print("--- RESULT ---")
    print("Intent:", result_policy.get("intent"))
    print("Answer:", result_policy.get("answer"))
    print("Sources:", result_policy.get("retrieved_sources"))
    

    input_state_general: Agentstate = {
        "query": "What is the capital of France?",
        "intent": "",
        "retrieved_chunks": [],
        "retrieved_sources": [],
        "answer": "",
        "confidence": ""
    }
    result_general = app.invoke(input_state_general)
    print("General query result:", result_general)
    print(f"Intent: {result_general['intent']}")
    print(f"answer: {result_general['answer']}")
    print(f"sources: {result_general['retrieved_sources']}")