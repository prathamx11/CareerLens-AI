import streamlit as st
import requests

# ======================================================
# API CONFIGURATION
# ======================================================

API_BASE_URL = "https://careerlens-backend.onrender.com"

UPLOAD_API_URL = f"{API_BASE_URL}/upload"
ASK_API_URL = f"{API_BASE_URL}/ask"
DOCUMENTS_API_URL = f"{API_BASE_URL}/documents"
SUMMARY_API_URL = f"{API_BASE_URL}/summarize"
DASHBOARD_API_URL = f"{API_BASE_URL}/dashboard"
DELETE_API_URL = f"{API_BASE_URL}/delete-document"


st.divider()
# ======================================================
# PAGE CONFIG
# ======================================================

st.set_page_config(
    page_title="CareerLens AI",
    page_icon="🎓",
    layout="wide"
)


# ======================================================
# SESSION STATE
# ======================================================

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ======================================================
# SIMPLE CSS
# ======================================================
st.markdown("""
<style>

/* Main App */
.stApp{
    background-color:#0E1117;
    color:white;
}

/* Main Container */
.block-container{
    max-width:1200px;
    padding-top:2rem;
}

/* Headers */
h1,h2,h3,h4,h5,h6{
    color:white;
}

/* Sidebar */
section[data-testid="stSidebar"]{
    background:#161B22;
}

/* Buttons */
.stButton>button{
    background:#7C3AED;
    color:white;
    border:none;
    border-radius:8px;
    padding:0.5rem 1rem;
}

.stButton>button:hover{
    background:#6D28D9;
    color:white;
}

/* Text Input */
.stTextInput input{
    background:#1F2937;
    color:white;
    border:1px solid #374151;
    border-radius:8px;
}

/* File Uploader */
[data-testid="stFileUploader"]{
    background:#161B22;
    border-radius:10px;
    padding:10px;
}

/* Metric Cards */
[data-testid="stMetric"]{
    background:#161B22;
    padding:15px; 
    border-radius:10px;
}

/* Hide Footer */
footer{
    visibility:hidden;
}

</style>
""", unsafe_allow_html=True)


# ======================================================
# SIDEBAR
# ======================================================

with st.sidebar:

    st.title("🎓 CareerLens AI")

    st.caption(
        "AI Career & Learning Assistant"
    )

    st.divider()

    st.write("### Features")

    st.write("📄 Upload PDFs")
    st.write("🤖 Ask Questions")
    st.write("📑 Generate Summary")

    st.divider()

    try:

        response = requests.get(
            API_BASE_URL,
            timeout=3
        )

        if response.status_code == 200:

            st.success("Backend Online")

        else:

            st.error("Backend Offline")

    except:

        st.error("Backend Offline")


# ======================================================
# HERO
# ======================================================

st.title("🎓 CareerLens AI")

st.caption(
    "AI-powered Career & Learning Assistant using RAG"
)

st.divider()

# ======================================================
# DASHBOARD
# ======================================================

dashboard = {
    "documents": 0,
    "pages": 0,
    "chunks": 0,
    "vectors": 0
}

try:

    response = requests.get(
        f"{API_BASE_URL}/dashboard",
        timeout=5
    )

    if response.status_code == 200:

        dashboard = response.json()

except:

    pass

st.subheader("📊 Dashboard")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Documents",
        dashboard["documents"]
    )

with col2:
    st.metric(
        "Pages",
        dashboard["pages"]
    )

with col3:
    st.metric(
        "Chunks",
        dashboard["chunks"]
    )

with col4:
    st.metric(
        "Vectors",
        dashboard["vectors"]
    )

st.divider()



# ======================================================
# UPLOAD PDF
# ======================================================

st.subheader("📂 Upload PDF")

st.caption(
    "Upload PDF notes, books, interview guides or roadmaps."
)

uploaded_file = st.file_uploader(
    "Choose a PDF",
    type=["pdf"]
)

if st.button("📤 Upload PDF"):

    if uploaded_file is None:

        st.warning(
            "Please choose a PDF first."
        )

    else:

        try:

            with st.spinner(
                "Processing document..."
            ):

                files = {

                    "file": (

                        uploaded_file.name,

                        uploaded_file.getvalue(),

                        "application/pdf"
                    )
                }

                response = requests.post(

                    UPLOAD_API_URL,

                    files=files,

                    timeout=180
                )

            result = response.json()

            if result.get(
                "duplicate",
                False
            ):

                st.warning(
                    f"'{result['existing_filename']}' is already uploaded."
                )

            elif "error" in result:

                st.error(
                    result["error"]
                )

            else:

                st.success(
                    "PDF uploaded successfully."
                )

                st.rerun()

        except requests.exceptions.ConnectionError: #   

            st.error(
                "Backend is not running."
            )

        except requests.exceptions.Timeout:

            st.error(
                "Processing took too long."
            )

        except Exception as error:

            st.error(error)

st.divider()


# ======================================================
# MY DOCUMENTS
# ======================================================

st.subheader("📑 My Documents")

try:

    response = requests.get(
        DOCUMENTS_API_URL,
        timeout=5
    )

    documents = response.json().get(
        "documents",
        []
    )

except:

    documents = []


if not documents:

    st.info(
        "No documents uploaded yet."
    )

else:

    for document in documents:

        col1, col2 = st.columns([8,2])

        with col1:

            st.write(
                f"📄 {document}"
            )

        with col2:

            if st.button(
                "🗑 Delete",
                key=document
            ):

                try:

                    delete_response = requests.delete(

                         f"{API_BASE_URL}/documents/{document}"

                    )

                    result = delete_response.json()

                    if "message" in result:

                        st.success(
                            result["message"]
                        )

                        st.rerun()

                    else:

                        st.error(
                            result["error"]
                        )

                except Exception as error:

                    st.error(error)

st.divider()

# ======================================================
# ASK CAREERLENS AI
# ======================================================

st.subheader("💬 Ask CareerLens AI")

question = st.text_input(
    "Ask a question from your documents",
    placeholder="Example: Explain Normalization in DBMS"
)

col1, col2 = st.columns([1,1])

with col1:

    ask_button = st.button(
        "🤖 Ask"
    )

with col2:

    clear_button = st.button(
        "🗑 Clear"
    )


if clear_button:

    st.session_state.chat_history = []

    st.rerun()


if ask_button:

    if not question.strip():

        st.warning(
            "Please enter a question."
        )

    else:

        try:

            with st.spinner(
                "Searching documents..."
            ):

                response = requests.post(

                    ASK_API_URL,

                    json={
                        "question": question
                    },

                    timeout=180
                )

            result = response.json()

            if "error" in result:

                st.error(
                    result["error"]
                )

            else:

                st.session_state.chat_history.append(
                    result
                )

                st.rerun()

        except requests.exceptions.ConnectionError:

            st.error(
                "Backend is not running."
            )

        except requests.exceptions.Timeout:

            st.error(
                "Request timed out."
            )

        except Exception as error:

            st.error(error)
            # ======================================================
# CHAT HISTORY
# ======================================================

for chat in reversed(
    st.session_state.chat_history
):

    st.markdown("---")

    st.markdown(
        f"### 🙋 Question\n{chat['question']}"
    )

    st.markdown(
        f"### 🤖 Answer\n{chat['answer']}"
    )

    if chat.get("best_similarity_score") is not None:

        st.caption(
            f"Similarity Score: {chat['best_similarity_score']:.3f}"
        )

    if chat.get("sources"):

        with st.expander("📚 Sources"):

            for source in chat["sources"]:

                st.write(
                    f"📄 {source['filename']} (Page {source['page']})"
                )
                
# ======================================================
# DOCUMENT SUMMARY
# ======================================================

st.divider()

st.subheader("📄 Generate Document Summary")

try:

    response = requests.get(
        DOCUMENTS_API_URL,
        timeout=5
    )

    documents = response.json().get(
        "documents",
        []
    )

except:

    documents = []


if not documents:

    st.info(
        "Upload a PDF to generate its summary."
    )

else:

    selected_document = st.selectbox(
        "Choose a document",
        documents
    )

    if st.button("📝 Generate Summary"):

        try:

            with st.spinner(
                "Generating summary..."
            ):

                response = requests.post(

                    SUMMARY_API_URL,

                    json={
                        "filename": selected_document
                    },

                    timeout=180
                )

            result = response.json()

            if "error" in result:

                st.error(
                    result["error"]
                )

            else:

                st.success(
                    "Summary generated successfully."
                )

                st.markdown(
                    result["summary"]
                )

                st.caption(
                    f"📄 {result['filename']}  |  "
                    f"Chunks Used: {result['total_chunks_used']}"
                )

        except requests.exceptions.ConnectionError:

            st.error(
                "Backend is not running."
            )

        except requests.exceptions.Timeout:

            st.error(
                "Summary generation timed out."
            )

        except Exception as error:

            st.error(error)