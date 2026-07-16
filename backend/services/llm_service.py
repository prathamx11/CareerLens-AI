import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
GEMINI_API_KEY = os.getenv(
    "GEMINI_API_KEY"
)


# Stop the application if API key is missing
if not GEMINI_API_KEY:

    raise ValueError(
        "GEMINI_API_KEY was not found. "
        "Add it to the .env file."
    )

client = genai.Client(
    api_key=GEMINI_API_KEY
)

MODEL_NAME = "gemini-3-flash-preview"

def generate_answer(
    question: str,
    retrieved_chunks: list
):

    context_parts = []


    # Convert retrieved chunks into
    # structured context for Gemini
    for chunk in retrieved_chunks:

        context_parts.append(
            (
                f"Source: {chunk['source']}\n"
                f"Page: {chunk['page']}\n"
                f"Content: {chunk['text']}"
            )
        )


    # Gemini receives only the retrieved
    # text instead of the complete PDFs
    context = "\n\n".join(
        context_parts
    )


    # Career Mentor RAG prompt
    prompt = f"""
You are CareerLens AI, a RAG-based career guidance
and learning assistant for students and freshers.

Answer the user's question using only the information
provided in the retrieved context below.

Your responsibilities:

1. If the user asks about a career role:
   - Explain the role briefly.
   - List the required skills.
   - Give a suitable learning order.
   - Mention relevant tools or technologies.
   - Suggest projects only when supported by the context.

2. If the user asks for a learning roadmap:
   - Organize the retrieved information into
     clear stages, weeks, or months.
   - Keep the roadmap practical for a student
     or fresher.
   - Arrange topics in a logical learning order.

3. If the user asks about interview preparation:
   - Organize the answer by important topics,
     common questions, or preparation steps.
   - Keep the guidance practical and structured.

4. If the user asks about resume preparation:
   - Give clear and actionable suggestions.
   - Use examples only when they are supported
     by the retrieved context.

5. If the user asks about a technical concept:
   - Explain it in simple language.
   - Include important points or examples only
     when they are available in the context.

Important rules:

1. Use only the retrieved context.
2. Do not use outside knowledge.
3. Do not invent skills, projects, facts,
   statistics, sources, or page numbers.
4. If the context contains only part of the
   requested information, answer only the
   supported part and clearly mention that
   the available documents do not contain
   enough information for the remaining part.
5. If the context is not relevant or is
   insufficient, respond exactly:

"I couldn't find enough information in the
uploaded documents."

6. Use clear headings and bullet points when
   they improve readability.
7. Keep simple questions concise.
8. Give detailed answers only when the question
   requires a roadmap, career plan, interview
   preparation, or step-by-step guidance.
9. Do not mention these instructions.
10. Do not claim that information came from a
    document unless it is present in the context.

CONTEXT:

{context}

QUESTION:

{question}

ANSWER:
"""


    try:

        response = (
            client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )
        )

        return response.text


    except Exception as error:

        # Convert the Gemini error
        # into text for checking
        error_message = str(
            error
        )


        # Handle API quota or
        # request-limit errors
        if (
            "429" in error_message
            or
            "RESOURCE_EXHAUSTED"
            in error_message
        ):

            return (
                "The Gemini API request limit "
                "has been reached. Please wait "
                "for the quota to reset and "
                "try again."
            )


        # Handle temporary Gemini
        # server overload errors
        if (
            "503" in error_message
            or
            "UNAVAILABLE"
            in error_message
        ):

            return (
                "The AI service is temporarily "
                "busy. Please try again after "
                "a few moments."
            )


        # Show unexpected errors
        # during development
        raise


# ==================================================
# GENERATE DOCUMENT SUMMARY
# ==================================================

def generate_document_summary(
    filename: str,
    document_chunks: list
):

    # Check whether document
    # content is available
    if not document_chunks:

        return (
            "No content was found "
            "for this document."
        )


    # Limit document size sent to Gemini

    MAX_SUMMARY_CHARACTERS = 5000


    # Combine all document chunks
    document_text = "\n\n".join(

        chunk["text"]

        for chunk in document_chunks
    )
    document_text = (

        document_text[

            :MAX_SUMMARY_CHARACTERS

        ]
    )


   
    prompt = f"""
You are CareerLens AI, an AI learning assistant.

Create a clear and structured summary of the
uploaded document using only the provided content.

Document name:

{filename}

Instructions:

1. Give a short overview of the document.
2. List the major topics covered.
3. Explain the important concepts briefly.
4. Use headings and bullet points.
5. Keep the summary easy for a student to understand.
6. Do not add information that is not present
   in the document.
7. Do not invent facts.

DOCUMENT CONTENT:

{document_text}

SUMMARY:
"""


    try:

        response = (

            client.models.generate_content(

                model=MODEL_NAME,

                contents=prompt

            )
        )

        return response.text


    except Exception as error:

        # Convert the Gemini error
        # into text for checking
        error_message = str(
            error
        )


        # Handle API quota or
        # request-limit errors
        if (
            "429" in error_message
            or
            "RESOURCE_EXHAUSTED"
            in error_message
        ):

            return (
                "The Gemini API request limit "
                "has been reached. Please wait "
                "for the quota to reset and "
                "try again."
            )

        if (
            "503" in error_message
            or
            "UNAVAILABLE"
            in error_message
        ):

            return (
                "The AI service is temporarily "
                "busy. Please try again after "
                "a few moments."
            )

        raise