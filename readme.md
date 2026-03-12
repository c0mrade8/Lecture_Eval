# AI-Powered Lecture Summary Evaluator

An automated multi-agent system designed to grade student lecture summaries against transcripts using RAG (Retrieval-Augmented Generation) and Large Language Models.

## 🚀 Features

- **Multi-Agent Architecture**: Utilizes specialized agents (Retriever, Analyst, Auditor, and Communicator) for unbiased grading.
- **RAG Integration**: Uses `sentence-transformers` for semantic search, ensuring student summaries are compared to the most relevant parts of the lecture.
- **Batch Processing**: Upload a `.docx` transcript and an `.xlsx` list of student summaries to generate a graded Excel report.
- **Modern Tech Stack**: Built with FastAPI, Agno (Phidata), and Google Gemini.

## 🛠️ Setup

1. Clone the repo: `git clone https://github.com/your-username/repo-name.git`
2. Create venv: `python -m venv venv`
3. Activate venv: `.\venv\Scripts\Activate.ps1`
4. Install: `pip install -r requirements.txt`
5. Set API Key: `$env:GOOGLE_API_KEY="your_api_key"`
6. Run: `uvicorn app:app --reload`

## 📂 Project Structure

- `app.py`: FastAPI backend and routes.
- `evaluator.py`: Multi-agent logic and RAG pipeline.
- `static/`: Frontend styling (CSS).
- `templates/`: User interface (HTML).
