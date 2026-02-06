from groq import Groq
from sqlalchemy.orm import Session
from sqlalchemy import text
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader
import re,os,faiss
import numpy as np

client = Groq(api_key=("YOUR API KEY"))
embed_model = SentenceTransformer("all-MiniLM-L6-v2")

def question_to_sql(question: str):
    prompt = f"""
You are an expert SQLite query generator.
Database schema:

patients(
    patient_id,
    name,
    age)
patient_visit(
    id,
    patient_id,
    visit_date)
prescriptions(
    id,
    patient_id,
    medicine,
    dosage)
insurance(
    id,
    patient_id,
    plan_name,
    coverage_status)
Task:
Generate a valid SQLite SQL query to answer the question.
Rules:
- Use ONLY given tables and columns
- Use JOINs if needed
- Return ONLY SQL

Question:
{question}
"""
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}])
    return completion.choices[0].message.content.strip()

def format_sql(sql: str) -> str:
    sql = re.sub(r"```sql", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"```", "", sql)
    return sql.strip()

def run_sql(db: Session, sql_query: str):
    result = db.execute(text(sql_query))
    return result.fetchall()

def explain(question: str, sql: str, result):
    prompt = f"""
Question:
{question}
Result:
{result}
Explain in simple terms.
No diagnosis.
No treatment advice.
"""
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )
    return completion.choices[0].message.content.strip()

def load_chunks(text, source, chunk_size=200):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append({
            "text": text[start:end],
            "source": source})
        start = end
    return chunks

def load_pdf_file(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text
    return text

def load_folders(folder_path):
    all_chunks = []
    for file in os.listdir(folder_path):
        if not file.endswith(".pdf"):
            continue
        file_path = os.path.join(folder_path, file)
        text = load_pdf_file(file_path)
        chunks = load_chunks(text, file)
        all_chunks.extend(chunks)
    return all_chunks

def embedding(chunks):
    texts = [c["text"] for c in chunks]
    embedded_value = embed_model.encode(texts)
    return embedded_value

def create_index(embedded_data):
    dim = embedded_data.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(np.array(embedded_data))
    return index

def search(chunks, query, index, top_k=5):
    query_embed = embed_model.encode([query])
    distance, indices = index.search(np.array(query_embed), top_k)
    return [chunks[i] for i in indices[0]]

def response(query, context):
    context_data = ""
    for data in context:
        context_data += data["text"] + "\n"
        context_data += data["source"] + "\n\n"

    prompt = f"""
Answer only from the following context.
No diagnosis.
No treatment advice.

Context:
{context_data}

Question:
{query}
"""
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )
    return completion.choices[0].message.content.strip()

def healthcare_rag_pipeline(db: Session, question: str):
    sql_query = question_to_sql(question)
    formatted_sql = format_sql(sql_query)
    sql_result = run_sql(db, formatted_sql)
    structured_answer = explain(question, sql_query, sql_result)
    return structured_answer
def pipeline(query):
    chunks = load_folders("docs")  
    embed = embedding(chunks)
    index = create_index(embed)
    search_data = search(chunks, query, index)
    unstructured_answer = response(query, search_data)
    final_answer = f"""
Structured Information:
{structured_answer}
Guidelines and Policies:
{unstructured_answer}"""
    return final_answer
