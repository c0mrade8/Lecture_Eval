import os
import json
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from docx import Document
from agno.agent import Agent
from agno.models.google import Gemini

# Use 1.5 Flash - 2.5 does not exist yet
MODEL = Gemini(id="gemini-2.5-flash")

# NOTE: Use environment variables for production!
os.environ["GEMINI_API_KEY"] = "AIzaSyDyzcb4qNtit2A_SNNFH8MK2jZpng9Kg1Y"

embed_model = SentenceTransformer("all-MiniLM-L6-v2")
chunks = []
chunk_embeddings = None

def extract_text_from_docx(file_bytes):
    from io import BytesIO
    doc = Document(BytesIO(file_bytes))
    return "\n".join([para.text for para in doc.paragraphs])

def chunk_text(text, chunk_size=4):
    sentences = text.split(". ")
    return [". ".join(sentences[i:i+chunk_size]) for i in range(0, len(sentences), chunk_size)]

def load_transcript(transcript_text):
    global chunks, chunk_embeddings
    chunks = chunk_text(transcript_text)
    chunk_embeddings = embed_model.encode(chunks)

def retrieval_agent(summary, top_k=5):
    summary_embedding = embed_model.encode([summary])
    similarities = cosine_similarity(summary_embedding, chunk_embeddings)[0]
    top_indices = np.argsort(similarities)[-top_k:][::-1]
    return "\n".join([chunks[i] for i in top_indices])

# Agents - Accessing .content is required for agno
keypoint_agent = Agent(model=MODEL, instructions="Extract key concepts from excerpts. Return JSON: {'keypoints': []}")
coverage_agent = Agent(model=MODEL, instructions="Compare summary vs keypoints. Return JSON: {'covered': [], 'missing': []}")
explanation_agent = Agent(model=MODEL, instructions="Explain the score in 2 concise sentences.")

def evaluate_summary(summary):
    context = retrieval_agent(summary)
    
    # Keypoint Extraction
    kp_res = keypoint_agent.run(f"Context: {context}")
    try:
        keypoints = json.loads(kp_res.content).get("keypoints", [])
    except:
        keypoints = []

    # Coverage Check
    cov_res = coverage_agent.run(f"Keypoints: {keypoints}\nSummary: {summary}")
    try:
        coverage = json.loads(cov_res.content)
        covered, missing = coverage.get("covered", []), coverage.get("missing", [])
    except:
        covered, missing = [], keypoints

    # Scoring Logic
    total = len(covered) + len(missing)
    score = round((len(covered) / total * 10), 2) if total > 0 else 0
    
    # Explanation
    exp_res = explanation_agent.run(f"Summary: {summary}\nScore: {score}")
    
    return {"score": score, "explanation": exp_res.content}