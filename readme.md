# 🎓 CareerLens AI

CareerLens AI is a RAG (Retrieval-Augmented Generation) based learning assistant that helps users learn from PDF documents.

Users can upload multiple PDF documents, ask questions, and generate summaries. The application retrieves the most relevant information from the uploaded documents using semantic search and generates answers with Google Gemini.

This project was built to understand how Retrieval-Augmented Generation (RAG) works using FastAPI, FAISS, Hugging Face embeddings, and Streamlit.

---

## ✨ Features

- 📄 Upload PDF documents
- 🤖 Ask questions from uploaded PDFs
- 📚 Generate document summaries
- 🗑 Delete uploaded documents
- 🚫 Duplicate PDF detection
- 🔍 Semantic search using FAISS
- 🧠 AI-generated answers using Google Gemini
- 📊 Dashboard showing document statistics

---

## 🛠 Tech Stack

### Frontend
- Streamlit

### Backend
- FastAPI

### AI Model
- Google Gemini

### Embedding Model
- Hugging Face Sentence Transformers (`all-MiniLM-L6-v2`)

### Vector Store
- FAISS

### PDF Processing
- PyMuPDF (fitz)

### Programming Language
- Python

---

## 📂 Project Structure

```
CareerLens-AI
│
├── backend
│   ├── services
│   ├── main.py
│   └── requirements.txt
│
├── frontend
│   ├── app.py
│   └── requirements.txt
│
├── uploads
├── vector_store
├── README.md
└── .gitignore
```

---

## ⚙️ How It Works

1. User uploads a PDF.
2. Text is extracted from the PDF.
3. The text is divided into smaller chunks.
4. Hugging Face generates embeddings for each chunk.
5. Embeddings are stored in FAISS.
6. When a user asks a question, the question is converted into an embedding.
7. FAISS retrieves the most relevant chunks.
8. Gemini generates an answer using only the retrieved context.

---

## 🏗 Architecture

```
                PDF Document
                     │
                     ▼
              Text Extraction
                     │
                     ▼
              Text Chunking
                     │
                     ▼
        Hugging Face Embeddings
                     │
                     ▼
                  FAISS
                     │
         Semantic Search
                     │
                     ▼
              Google Gemini
                     │
                     ▼
                Final Answer
```

---

## 🚀 API Endpoints

| Method | Endpoint | Description |
|---------|----------|-------------|
| POST | `/upload` | Upload a PDF |
| POST | `/ask` | Ask questions |
| POST | `/summarize` | Generate document summary |
| GET | `/documents` | View uploaded documents |
| DELETE | `/documents/{filename}` | Delete a document |
| GET | `/dashboard` | View dashboard statistics |

---

## 💻 Installation

### Clone the repository

```bash
git clone https://github.com/your-username/CareerLens-AI.git
```

### Go to the project folder

```bash
cd CareerLens-AI
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the FastAPI backend

```bash
uvicorn backend.main:app --reload
```

### Run the Streamlit frontend

```bash
streamlit run frontend/app.py
```

---

## 📷 Screenshots

Add screenshots after deploying the project.

Example:

- Home Page
- Upload PDF
- Ask Questions
- Document Summary

---

## 🎯 Future Improvements

- Support DOCX files
- OCR support for scanned PDFs
- Chat history
- Cloud vector database
- User authentication

---

## 📖 What I Learned

While building this project, I learned:

- Retrieval-Augmented Generation (RAG)
- Semantic Search
- FAISS Vector Database
- Hugging Face Embeddings
- Google Gemini API
- FastAPI
- Streamlit
- REST API development

---

