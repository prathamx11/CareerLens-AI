import streamlit as st
import requests

 # i have added everything in one file- app.py(control the page), stylescss,api(backend call,get,post,delete)
 # component like cards,metric,ui and helper function
# ==================================================
# API CONFIGURATION
# ==================================================

API_BASE_URL = "http://127.0.0.1:8000"

UPLOAD_API_URL = f"{API_BASE_URL}/upload"
ASK_API_URL = f"{API_BASE_URL}/ask"
DOCUMENTS_API_URL = f"{API_BASE_URL}/documents"
SUMMARY_API_URL = f"{API_BASE_URL}/summarize"

 
# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="CareerLens AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# SESSION STATE
# ==================================================

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "total_pages" not in st.session_state:
    st.session_state.total_pages = 0

if "total_vectors" not in st.session_state:
    st.session_state.total_vectors = 0

if "embedding_dimension" not in st.session_state:
    st.session_state.embedding_dimension = 384

if "last_document" not in st.session_state:
    st.session_state.last_document = "No document processed"


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown(
    """
    <style>

    /* Main application */

    .stApp {
        background-color: #f8f9fd;
    }


    /* Main content width */

    .block-container {
        max-width: 1320px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }


    /* Hide Streamlit footer */

    footer {
        visibility: hidden;
    }


    /* ==================================================
       SIDEBAR
       ================================================== */

    section[data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e9eaf2;
    }


    section[data-testid="stSidebar"]
    > div {

        padding-top: 1.3rem;
    }


    /* Sidebar logo */

    .sidebar-logo {

        display: flex;

        align-items: center;

        gap: 10px;

        color: #24243a;

        font-size: 22px;

        font-weight: 800;

        margin-bottom: 5px;
    }


    /* Sidebar subtitle */

    .sidebar-subtitle {

        color: #9a9aac;

        font-size: 12px;

        line-height: 1.5;

        margin-bottom: 30px;
    }


    /* Navigation item */

    .nav-active {

        padding: 12px 14px;

        margin-bottom: 7px;

        color: #7257d9;

        background-color: #f0ebff;

        border-radius: 9px;

        font-size: 14px;

        font-weight: 650;
    }


    .nav-item {

        padding: 12px 14px;

        margin-bottom: 7px;

        color: #505064;

        border-radius: 9px;

        font-size: 14px;

        font-weight: 500;
    }


    .nav-item:hover {

        color: #7257d9;

        background-color: #f8f5ff;
    }


    /* AI status */

    .status-card {

        padding: 15px;

        margin-top: 40px;

        background-color: #ffffff;

        border: 1px solid #e7e8ef;

        border-radius: 12px;
    }


    .status-title {

        color: #555568;

        font-size: 12px;

        font-weight: 650;

        margin-bottom: 8px;
    }


    .status-online {

        color: #22a75a;

        font-size: 12px;
    }


    .online-dot {

        display: inline-block;

        width: 8px;

        height: 8px;

        margin-right: 7px;

        background-color: #32d277;

        border-radius: 50%;
    }


    /* ==================================================
       MAIN HEADER
       ================================================== */

    .page-title {

        color: #202033;

        font-size: 31px;

        font-weight: 800;

        letter-spacing: -0.8px;

        margin-bottom: 5px;
    }


    .page-subtitle {

        color: #858597;

        font-size: 14px;

        margin-bottom: 25px;
    }


    /* ==================================================
       UPLOAD CARD
       ================================================== */

    .upload-card {

        position: relative;

        min-height: 185px;

        padding: 28px 31px;

        margin-bottom: 27px;

        overflow: hidden;

        background:

            linear-gradient(
                110deg,
                #ffffff 0%,
                #ffffff 67%,
                #f3efff 100%
            );

        border: 1px solid #e8e8f0;

        border-radius: 16px;

        box-shadow:

            0 5px 20px

            rgba(
                72,
                64,
                120,
                0.04
            );
    }


    .upload-card::after {

        content: "";

        position: absolute;

        right: 55px;

        top: 32px;

        width: 120px;

        height: 120px;

        background:

            linear-gradient(
                145deg,
                #ddd3ff,
                #a78bfa
            );

        opacity: 0.28;

        border-radius:

            32px 70px 35px 65px;

        transform:

            rotate(-12deg);
    }


    .upload-title {

        position: relative;

        z-index: 2;

        color: #25253a;

        font-size: 22px;

        font-weight: 750;

        margin-bottom: 8px;
    }


    .upload-description {

        position: relative;

        z-index: 2;

        max-width: 600px;

        color: #858597;

        font-size: 13px;

        line-height: 1.6;

        margin-bottom: 10px;
    }


    /* ==================================================
       STATISTIC CARDS
       ================================================== */

    .section-title {

        color: #29293d;

        font-size: 18px;

        font-weight: 750;

        margin-top: 8px;

        margin-bottom: 15px;
    }


    .stat-card {

        min-height: 125px;

        padding: 20px;

        background-color: #ffffff;

        border: 1px solid #e8e8f0;

        border-radius: 14px;

        box-shadow:

            0 4px 18px

            rgba(
                72,
                64,
                120,
                0.035
            );
    }


    .stat-label {

        color: #9292a3;

        font-size: 12px;

        margin-bottom: 14px;
    }


    .stat-value {

        color: #27273b;

        font-size: 25px;

        font-weight: 800;

        margin-bottom: 7px;
    }


    .stat-note {

        color: #30a767;

        font-size: 11px;
    }


    /* ==================================================
       QUICK ASK CARD
       ================================================== */

    .quick-card {

        padding: 25px;

        margin-top: 28px;

        background-color: #ffffff;

        border: 1px solid #e8e8f0;

        border-radius: 15px;

        box-shadow:

            0 4px 18px

            rgba(
                72,
                64,
                120,
                0.035
            );
    }


    /* ==================================================
       INPUT
       ================================================== */

    .stTextInput input {

        min-height: 49px;

        padding-left: 16px;

        color: #303044;

        background-color: #fafafe;

        border: 1px solid #e5e5ed;

        border-radius: 10px;
    }


    .stTextInput input:focus {

        border-color: #9275ea;

        box-shadow:

            0 0 0 3px

            rgba(
                146,
                117,
                234,
                0.10
            );
    }


    /* ==================================================
       BUTTONS
       ================================================== */

    .stButton > button {

        min-height: 43px;

        color: white;

        background:

            linear-gradient(
                90deg,
                #9270e9,
                #7653db
            );

        border: none;

        border-radius: 9px;

        font-weight: 650;
    }


    .stButton > button:hover {

        color: white;

        border: none;

        background:

            linear-gradient(
                90deg,
                #8060db,
                #6846cd
            );

        box-shadow:

            0 7px 18px

            rgba(
                118,
                83,
                219,
                0.20
            );
    }


    /* ==================================================
       TABS
       ================================================== */

    .stTabs [

        data-baseweb="tab-list"

    ] {

        gap: 8px;

        margin-top: 28px;

        padding: 5px;

        background-color: #ffffff;

        border: 1px solid #e8e8f0;

        border-radius: 12px;
    }


    .stTabs [

        data-baseweb="tab"

    ] {

        height: 45px;

        padding:

            0 24px;

        border-radius: 8px;

        font-weight: 600;
    }


    .stTabs [

        aria-selected="true"

    ] {

        color: #7257d9 !important;

        background-color:

            #f0ebff !important;
    }


    /* ==================================================
       CHAT
       ================================================== */

    [data-testid="stChatMessage"] {

        padding: 17px;

        margin-bottom: 12px;

        background-color: #ffffff;

        border: 1px solid #e8e8f0;

        border-radius: 13px;
    }


    /* ==================================================
       SOURCE CARD
       ================================================== */

    .source-card {

        padding: 11px 14px;

        margin-top: 8px;

        color: #6551bb;

        background-color: #f5f1ff;

        border: 1px solid #e4dcff;

        border-radius: 8px;

        font-size: 13px;
    }


    /* ==================================================
       EMPTY STATE
       ================================================== */

    .empty-state {

        padding: 35px;

        margin-top: 18px;

        color: #9090a1;

        text-align: center;

        background-color: #ffffff;

        border: 1px dashed #dcdce7;

        border-radius: 13px;
    }


    /* ==================================================
       SUMMARY
       ================================================== */

    .summary-card {

        padding: 25px;

        margin-top: 20px;

        background-color: #ffffff;

        border: 1px solid #e8e8f0;

        border-radius: 14px;
    }


    /* ==================================================
       FOOTER
       ================================================== */

    .footer-text {

        padding-top: 35px;

        color: #aaaabb;

        text-align: center;

        font-size: 12px;
    }

    </style>
    """,

    unsafe_allow_html=True
)


# ==================================================
# CHECK BACKEND STATUS
# ==================================================

backend_online = False

try:

    backend_response = requests.get(
        API_BASE_URL,
        timeout=3
    )

    backend_online = (
        backend_response.status_code
        == 200
    )

except requests.RequestException:

    backend_online = False


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown(
        """
        <div class="sidebar-logo">

        🎓 CareerLens AI

        </div>

        <div class="sidebar-subtitle">

        Document Learning Assistant

        </div>
        """,

        unsafe_allow_html=True
    )


    st.markdown(
        """
        <div class="nav-active">

        ▣ &nbsp; Upload PDF

        </div>

        <div class="nav-item">

        ◇ &nbsp; Ask Documents

        </div>

        <div class="nav-item">

        ▤ &nbsp; Summarize PDF

        </div>

        <div class="nav-item">

        □ &nbsp; My Documents

        </div>
        """,

        unsafe_allow_html=True
    )


    st.markdown(
        "<br><br>",

        unsafe_allow_html=True
    )


    if backend_online:

        status_text = """

        <span class="online-dot">

        </span>

        AI system operational

        """

    else:

        status_text = """

        Backend offline

        """


    st.markdown(
        f"""
        <div class="status-card">

        <div class="status-title">

        AI Status

        </div>

        <div class="status-online">

        {status_text}

        </div>

        </div>
        """,

        unsafe_allow_html=True
    )


# ==================================================
# MAIN HEADER
# ==================================================

st.markdown("""
<div style="
background: linear-gradient(135deg,#6C63FF,#8B5CF6);
padding:35px;
border-radius:18px;
text-align:center;
color:white;
margin-bottom:25px;
box-shadow:0 8px 25px rgba(108,99,255,0.25);
">

<h1 style="margin:0;font-size:42px;">
🎓 CareerLens AI
</h1>

<h3 style="margin-top:10px;font-weight:400;">
AI-Powered Career & Learning Assistant
</h3>

<p style="margin-top:18px;font-size:18px;">
📄 Upload PDFs &nbsp;&nbsp;|&nbsp;&nbsp;
🧠 Ask Questions &nbsp;&nbsp;|&nbsp;&nbsp;
📚 Generate Summaries
</p>

</div>
""", unsafe_allow_html=True)


# ==================================================
# UPLOAD CARD
# ==================================================

st.markdown(
    """
    <div class="upload-card">

    <div class="upload-title">

    Upload your documents

    </div>

    <div class="upload-description">

    Add PDF notes, placement resources,
    technical material, or career guides
    to your personal knowledge base.

    </div>

    </div>
    """,

    unsafe_allow_html=True
)


uploaded_file = st.file_uploader(

    "Choose PDF",

    type=["pdf"],

    label_visibility="collapsed"
)


upload_column, empty_column = (

    st.columns(
        [
            1.3,
            6
        ]
    )
)


with upload_column:

    process_button = st.button(

        "Upload PDF",

        use_container_width=True
    )


if process_button:

    if uploaded_file is None:

        st.warning(

            "Select a PDF before uploading."
        )

    else:

        try:

            with st.spinner(

                "Building document knowledge..."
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

                    "This document is already "
                    "available in your knowledge base."
                )


                st.info(

                    "Existing document: "

                    + result[
                        "existing_filename"
                    ]
                )


            elif "error" in result:

                st.error(

                    result["error"]
                )


            else:

                st.success(

                    "Document added successfully."
                )


                st.session_state.total_pages = (

                    result[

                        "total_pages_with_text"

                    ]
                )


                st.session_state.total_vectors = (

                    result[

                        "total_vectors_stored"

                    ]
                )


                st.session_state.embedding_dimension = (

                    result[

                        "embedding_dimension"

                    ]
                )


                st.session_state.last_document = (

                    result[
                        "filename"
                    ]
                )


                st.rerun()


        except requests.exceptions.ConnectionError:

            st.error(

                "Could not connect to FastAPI."
            )


        except requests.exceptions.Timeout:

            st.error(

                "PDF processing took too long."
            )


        except Exception as error:

            st.error(

                f"Unexpected error: {error}"
            )


# ==================================================
# GET DOCUMENT LIST
# ==================================================

documents = []

try:

    documents_response = requests.get(

        DOCUMENTS_API_URL,

        timeout=10
    )


    if (

        documents_response.status_code

        == 200

    ):

        documents = (

            documents_response.json().get(

                "documents",

                []

            )
        )


except requests.RequestException:

    documents = []


# ==================================================
# KNOWLEDGE BASE STATISTICS
# ==================================================
dashboard = {}

try:

    response = requests.get(
        f"{API_BASE_URL}/dashboard",
        timeout=5
    )

    if response.status_code == 200:

        dashboard = response.json()

except:

    dashboard = {}

st.markdown(
    """
    <div class="section-title">

    Your Knowledge Base

    </div>
    """,
    unsafe_allow_html=True
)
st.markdown("""
<div style="
background: linear-gradient(135deg,#6C63FF,#8B5CF6);
padding:35px;
border-radius:18px;
text-align:center;
color:white;
margin-bottom:25px;
box-shadow:0 8px 25px rgba(108,99,255,0.25);
">

<h1 style="margin:0;font-size:42px;">
🎓 CareerLens AI
</h1>

<h3 style="margin-top:10px;font-weight:400;">
AI-Powered Career & Learning Assistant
</h3>

<p style="margin-top:18px;font-size:18px;">
📄 Upload PDFs &nbsp;&nbsp;|&nbsp;&nbsp;
🧠 Ask Questions &nbsp;&nbsp;|&nbsp;&nbsp;
📚 Generate Summaries
</p>

</div>
""", unsafe_allow_html=True)


# ==================================================
# FEATURE TABS
# ==================================================

ask_tab, summary_tab = st.tabs(

    [

        "Ask Documents",

        "Summarize PDF"

    ]
)


# ==================================================
# ASK TAB
# ==================================================

with ask_tab:

    st.markdown(
        """
        <div class="section-title">

        Quick Ask

        </div>
        """,

        unsafe_allow_html=True
    )


    question = st.text_input(

        "Question",

        placeholder=(

            "What would you like "
            "to learn today?"

        ),

        label_visibility="collapsed"
    )


    ask_column, clear_column, blank = (

        st.columns(

            [
                1.2,
                1,
                6
            ]
        )
    )


    with ask_column:

        ask_button = st.button(

            "Ask CareerLens",

            type="primary",

            use_container_width=True
        )


    with clear_column:

        clear_button = st.button(

            "Clear Chat",

            use_container_width=True
        )


    if clear_button:

        st.session_state.chat_history = []

        st.rerun()


    if ask_button:

        if not question.strip():

            st.warning(

                "Enter a question first."
            )

        else:

            try:

                with st.spinner(

                    "Searching your documents..."
                ):

                    answer_response = (

                        requests.post(

                            ASK_API_URL,

                            json={

                                "question":

                                question

                            },

                            timeout=120
                        )
                    )


                result = (

                    answer_response.json()
                )


                if "error" in result:

                    st.error(

                        result["error"]
                    )


                else:

                    st.session_state.chat_history.append(

                        {

                            "question":

                            question,


                            "answer":

                            result[
                                "answer"
                            ],


                            "sources":

                            result.get(

                                "sources",

                                []

                            )

                        }
                    )


                    st.rerun()


            except requests.exceptions.ConnectionError:

                st.error(

                    "Could not connect "
                    "to FastAPI."
                )


            except requests.exceptions.Timeout:

                st.error(

                    "Answer generation "
                    "took too long."
                )


            except Exception as error:

                st.error(

                    f"Unexpected error: {error}"
                )


    if not st.session_state.chat_history:

        st.markdown(
            """
            <div class="empty-state">

            Ask definitions, concepts,
            explanations, or questions
            available in your uploaded PDFs.

            </div>
            """,

            unsafe_allow_html=True
        )


    else:

        for chat in (

            st.session_state.chat_history

        ):


            with st.chat_message(

                "user"

            ):

                st.write(

                    chat["question"]
                )


            with st.chat_message(

                "assistant"

            ):

                st.markdown(

                    chat["answer"]
                )


                if chat["sources"]:


                    with st.expander(

                        "View Sources"

                    ):


                        for source in (

                            chat["sources"]

                        ):


                            st.markdown(

                                f"""
                                <div
                                class="source-card">

                                📄

                                <b>

                                {
                                source[
                                    "filename"
                                ]
                                }

                                </b>

                                &nbsp; • &nbsp;

                                Page

                                {
                                source[
                                    "page"
                                ]
                                }

                                </div>
                                """,

                                unsafe_allow_html=True
                            )


# ==================================================
# SUMMARY TAB
# ==================================================

with summary_tab:

    st.markdown(
        """
        <div class="section-title">

        Document Summary

        </div>
        """,

        unsafe_allow_html=True
    )


    if documents:

        selected_document = (

            st.selectbox(

                "Select a document",

                documents
            )
        )


        summary_button = st.button(

            "Generate Summary",

            type="primary"
        )


        if summary_button:

            try:

                with st.spinner(

                    "Generating document summary..."
                ):


                    summary_response = (

                        requests.post(

                            SUMMARY_API_URL,

                            json={

                                "filename":

                                selected_document

                            },

                            timeout=180
                        )
                    )


                summary_result = (

                    summary_response.json()
                )


                if "error" in summary_result:

                    st.error(

                        summary_result[
                            "error"
                        ]
                    )


                else:

                    st.success(

                        "Summary generated."
                    )


                    st.markdown(
                        """
                        <div
                        class="summary-card">
                        """,

                        unsafe_allow_html=True
                    )


                    st.markdown(

                        summary_result[
                            "summary"
                        ]
                    )


                    st.markdown(

                        "</div>",

                        unsafe_allow_html=True
                    )


                    st.caption(

                        "Document: "

                        + summary_result[

                            "filename"

                        ]

                        + " • Chunks used: "

                        + str(

                            summary_result[

                                "total_chunks_used"

                            ]
                        )
                    )


            except requests.exceptions.ConnectionError:

                st.error(

                    "Could not connect "
                    "to FastAPI."
                )


            except requests.exceptions.Timeout:

                st.error(

                    "Summary generation "
                    "took too long."
                )


            except Exception as error:

                st.error(

                    f"Unexpected error: {error}"
                )


    else:

        st.info(

            "Upload and process a PDF "
            "before generating a summary."
        )


# ==================================================
# FOOTER
# ==================================================

st.markdown(
    """
    <div class="footer-text">

    CareerLens AI

    &nbsp; • &nbsp;

    RAG-powered document learning

    &nbsp; • &nbsp;

    FastAPI + FAISS + Gemini

    </div>
    """,

    unsafe_allow_html=True
)