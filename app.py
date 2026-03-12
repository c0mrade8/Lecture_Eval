from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import pandas as pd
import os
from evaluator import load_transcript, evaluate_summary, extract_text_from_docx

app = FastAPI()

# Mount static and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/evaluate-batch")
async def evaluate_batch(transcript: UploadFile = File(...), summaries: UploadFile = File(...)):
    # 1. Process Word Doc
    t_content = await transcript.read()
    transcript_text = extract_text_from_docx(t_content)
    load_transcript(transcript_text)

    # 2. Process Excel
    df = pd.read_excel(summaries.file)
    results = []
    
    for _, row in df.iterrows():
        eval_data = evaluate_summary(str(row["Summary"]))
        results.append({
            "Name": row.get("Name", "N/A"),
            "Roll": row.get("Roll", "N/A"),
            "Score": eval_data["score"],
            "Explanation": eval_data["explanation"]
        })

    # 3. Export
    output_path = "evaluation_results.xlsx"
    pd.DataFrame(results).to_excel(output_path, index=False)
    return FileResponse(output_path, filename="evaluation_results.xlsx")