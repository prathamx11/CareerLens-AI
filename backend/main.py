import os
import shutil
import faiss 

from fastapi import FastAPI, File, UploadFile
from pydantic import BaseModel

from backend.services.pdf_processor import (
    extract_text_from_pdf,
)

from backend.services.text_chunker import (
    create_chunks,
)

from backend.services.embedding_service import (
    generate_embeddings,
    generate_query_embedding,
)

from backend.services.vector_store import (
    save_to_vector_store,
    search_vector_store,
    delete_document_from_vector_store,
    INDEX_PATH,
    METADATA_PATH
)

from backend.services.llm_service import (
    generate_answer,
    generate_document_summary,
)

from backend.services.document_service import (
    generate_file_hash,
    is_duplicate_document,
    register_document,
    get_processed_documents,
    get_document_chunks,
    remove_document_from_registry,
)


# Similarity threshold for irrelevant questions
SIMILARITY_THRESHOLD = 0.35


# Request body for /retrieve and /ask
class QuestionRequest(BaseModel):
    question: str


# Request body for /summarize
class SummaryRequest(BaseModel):
    filename: str


# Create FastAPI application
app = FastAPI(
    title="CareerLens-AI",
    description=(
        "Backend API for the RAG-based "
        "career and learning assistant"
    ),
)


# Create upload folder if it does not exist
UPLOAD_DIRECTORY = "uploads"

os.makedirs(
    UPLOAD_DIRECTORY,
    exist_ok=True,
)


# Home endpoint
@app.get("/")
def home():

    return {
        "message": (
            "CareerLens-AI Backend API "
            "is running successfully."
        )
    }


# PDF upload endpoint
@app.post("/upload")
def upload_pdf(
    file: UploadFile = File(...),
):

    # Get a safe filename
    filename = (
        file.filename
        or "uploaded_document.pdf"
    )

    # Allow only PDF files
    if not filename.lower().endswith(
        ".pdf"
    ):

        return {
            "error": (
                "Only PDF files are allowed."
            )
        }

    # Create the PDF file path
    file_path = os.path.join(
        UPLOAD_DIRECTORY,
        filename,
    )

    # Save the uploaded PDF
    with open(
        file_path,
        "wb",
    ) as saved_file:

        shutil.copyfileobj(
            file.file,
            saved_file,
        )

    # Generate a unique hash
    file_hash = generate_file_hash(
        file_path=file_path,
    )

    # Check whether the PDF
    # was already processed
    existing_document = (
        is_duplicate_document(
            file_hash=file_hash,
        )
    )

    # Stop processing if PDF is duplicate
    if existing_document:

        # Delete newly uploaded copy
        if os.path.exists(
            file_path
        ):

            os.remove(
                file_path
            )

        return {
            "duplicate": True,
            "message": (
                "This PDF has already "
                "been processed."
            ),
            "existing_filename": (
                existing_document[
                    "filename"
                ]
            ),
        }

    # Extract text page by page
    pages = extract_text_from_pdf(
        file_path=file_path,
        filename=filename,
    )

    # Check whether text was extracted
    if not pages:

        if os.path.exists(
            file_path
        ):

            os.remove(
                file_path
            )

        return {
            "error": (
                "No readable text was found "
                "in this PDF. The PDF may be "
                "scanned or image-based. "
                "Please upload a text-based PDF."
            )
        }

    # Create overlapping text chunks
    chunks = create_chunks(
        pages_data=pages,
        chunk_size=500,
        chunk_overlap=100,
    )

    # Check whether chunks were created
    if not chunks:

        if os.path.exists(
            file_path
        ):

            os.remove(
                file_path
            )

        return {
            "error": (
                "Text was extracted, but no "
                "usable chunks could be created."
            )
        }

    # Generate vector embeddings
    embeddings = generate_embeddings(
        chunks=chunks,
    )

    # Check whether embeddings
    # were generated
    if (
        embeddings is None
        or len(embeddings) == 0
    ):

        if os.path.exists(
            file_path
        ):

            os.remove(
                file_path
            )

        return {
            "error": (
                "Embeddings could not be "
                "generated from this document."
            )
        }

    # Add vectors to FAISS
    vector_store_result = (
        save_to_vector_store(
            embeddings=embeddings,
            chunks=chunks,
        )
    )

    # Register document after
    # successful vector storage
    register_document(
        filename=filename,
        file_hash=file_hash,
    )

    # Return PDF-processing details
    return {
        "duplicate": False,
        "message": (
            "PDF processed and added "
            "to the vector store successfully."
        ),
        "filename": filename,
        "total_pages_with_text": len(
            pages
        ),
        "total_chunks_created": len(
            chunks
        ),
        "new_vectors_added": (
            vector_store_result[
                "new_vectors_added"
            ]
        ),
        "previous_vectors": (
            vector_store_result[
                "previous_vectors"
            ]
        ),
        "total_vectors_stored": (
            vector_store_result[
                "total_vectors_stored"
            ]
        ),
        "embedding_dimension": (
            vector_store_result[
                "embedding_dimension"
            ]
        ),
    }


# List processed documents
@app.get("/documents")
def list_documents():

    documents = (
        get_processed_documents()
    )

    return {
        "total_documents": len(
            documents
        ),
        "documents": documents,
    }


# Document summary endpoint
@app.post("/summarize")
def summarize_document(
    request: SummaryRequest,
):

    filename = (
        request.filename.strip()
    )

    if not filename:

        return {
            "error": (
                "Please select a document."
            )
        }

    document_chunks = (
        get_document_chunks(
            filename=filename,
        )
    )

    if not document_chunks:

        return {
            "error": (
                "No content was found "
                "for the selected document."
            )
        }

    summary = (
        generate_document_summary(
            filename=filename,
            document_chunks=(
                document_chunks
            ),
        )
    )

    pages = sorted(
        {
            chunk["page"]
            for chunk in document_chunks
        }
    )

    return {
        "filename": filename,
        "total_chunks_used": len(
            document_chunks
        ),
        "pages_used": pages,
        "summary": summary,
    }


# Retrieval testing endpoint
@app.post("/retrieve")
def retrieve_information(
    request: QuestionRequest,
):

    # Remove extra spaces
    question = (
        request.question.strip()
    )

    # Check empty question
    if not question:

        return {
            "error": (
                "Question cannot be empty."
            )
        }

    # Generate question embedding
    query_embedding = (
        generate_query_embedding(
            question=question,
        )
    )

    # Retrieve top 10 chunks
    retrieved_chunks = (
        search_vector_store(
            query_embedding=(
                query_embedding
            ),
            top_k=10,
        )
    )

    return {
        "question": question,
        "total_results": len(
            retrieved_chunks
        ),
        "retrieved_chunks": (
            retrieved_chunks
        ),
    }


#  question-answer endpoint
@app.post("/ask")
def ask_question(
    request: QuestionRequest,
):

    question = (
        request.question.strip()
    )

    if not question:

        return {
            "error": (
                "Question cannot be empty."
            )
        }

    # Generate question embedding
    query_embedding = (
        generate_query_embedding(
            question=question,
        )
    )
    retrieved_chunks = (
        search_vector_store(
            query_embedding=(
                query_embedding
            ),
            top_k=10,
        )
    )

    if not retrieved_chunks:

        return {
            "question": question,
            "answer": (
                "I couldn't find enough "
                "information in the "
                "uploaded documents."
            ),
            "sources": [],
        }

    # Get highest similarity score
    best_score = (
        retrieved_chunks[0][
            "similarity_score"
        ]
    )

    print(
        "Best similarity score:",
        best_score,
    )

    # Reject unrelated questions
    if (
        best_score
        < SIMILARITY_THRESHOLD
    ):

        return {
            "question": question,
            "answer": (
                "I couldn't find enough "
                "information in the "
                "uploaded documents."
            ),
            "sources": [],
        }

    # Generate answer using Gemini
    answer = generate_answer(
        question=question,
        retrieved_chunks=(
            retrieved_chunks
        ),
    )

    # Create unique source citations
    sources = []

    for chunk in retrieved_chunks:

        source = {
            "filename": (
                chunk["source"]
            ),
            "page": (
                chunk["page"]
            ),
        }

        if source not in sources:

            sources.append(
                source
            )

    # Return final answer
    return {
        "question": question,
        "answer": answer,
        "best_similarity_score": (
            best_score
        ),
        "sources": sources,
    }
    
@app.delete("/documents/{filename}")
def delete_document(
    filename: str
):

    file_path = os.path.join(
        UPLOAD_DIRECTORY,
        filename
    )

    deleted = delete_document_from_vector_store(
        filename
    )

    remove_document_from_registry(
        filename
    )

    if os.path.exists(
        file_path
    ):
        os.remove(
            file_path
        )

    if not deleted:

        return {
            "success": False,
            "message": "Document not found."
        }

    return {
        "success": True,
        "message": f"{filename} deleted successfully."
    }
    
@app.get("/dashboard")
def get_dashboard():

    documents = get_processed_documents()

    total_documents = len(documents)

    total_vectors = 0

    if os.path.exists(INDEX_PATH):

        index = faiss.read_index(
            INDEX_PATH
        )

        total_vectors = index.ntotal

    total_pages = 0

    total_chunks = 0

    if os.path.exists(METADATA_PATH):

        import json

        with open(
            METADATA_PATH,
            "r",
            encoding="utf-8"
        ) as file:

            metadata = json.load(file)

        total_chunks = len(metadata)

        pages = set()

        for chunk in metadata:

            pages.add(
                (
                    chunk["source"],
                    chunk["page"]
                )
            )

        total_pages = len(pages)

    return {

        "documents": total_documents,

        "pages": total_pages,

        "chunks": total_chunks,

        "vectors": total_vectors

    }