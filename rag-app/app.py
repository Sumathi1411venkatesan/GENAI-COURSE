import os
import tempfile
import streamlit as st
from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from langchain_openai import OpenAIEmbeddings
from langchain_openai import ChatOpenAI

# --------------------------------------------------
# Load Environment Variables
# --------------------------------------------------
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    st.error("OPENAI_API_KEY not found in .env file.")
    st.stop()

# --------------------------------------------------
# Streamlit Configuration
# --------------------------------------------------
st.set_page_config(
    page_title="RAG PDF Chat",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Retrieval-Augmented Generation (RAG) App")
st.write("Upload a PDF and ask questions about its contents.")

# --------------------------------------------------
# Session State
# --------------------------------------------------
if "qa_chain" not in st.session_state:
    st.session_state.qa_chain = None

if "processed_file" not in st.session_state:
    st.session_state.processed_file = None

# --------------------------------------------------
# Upload PDF
# --------------------------------------------------
uploaded_file = st.file_uploader(
    "Upload a PDF",
    type=["pdf"]
)

# --------------------------------------------------
# Process PDF
# --------------------------------------------------
if uploaded_file is not None:

    if st.session_state.processed_file != uploaded_file.name:

        with st.spinner("Building Vector Database..."):

            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                tmp_file.write(uploaded_file.getbuffer())
                pdf_path = tmp_file.name

            # Load PDF
            loader = PyPDFLoader(pdf_path)
            documents = loader.load()

            # Check readable text
            if len(documents) == 0:
                st.error("No readable text found in the PDF.")
                st.stop()

            # Split into chunks
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200
            )

            chunks = splitter.split_documents(documents)

            # Create embeddings
            embeddings = OpenAIEmbeddings()

            # Create vector database
            vectorstore = FAISS.from_documents(
                chunks,
                embeddings
            )

            retriever = vectorstore.as_retriever(
                search_kwargs={"k": 3}
            )

            # LLM
            llm = ChatOpenAI(
                model="gpt-4o-mini",
                temperature=0
            )

            # Create RAG prompt
            prompt = ChatPromptTemplate.from_template(
                """You are a helpful assistant. Answer the question based on the provided context.

Context:
{context}

Question: {question}

Answer:"""
            )

            # Retrieval Chain using LCEL
            def format_docs(docs):
                return "\n\n".join(doc.page_content for doc in docs)

            qa_chain = (
                {"context": retriever | format_docs, "question": RunnablePassthrough()}
                | prompt
                | llm
                | StrOutputParser()
            )

            # Save in session state
            st.session_state.qa_chain = qa_chain
            st.session_state.processed_file = uploaded_file.name

        st.success("✅ Vector Database Ready!")

# --------------------------------------------------
# Ask Questions
# --------------------------------------------------
if st.session_state.qa_chain is not None:

    st.divider()

    question = st.text_input(
        "Ask a question about the uploaded PDF"
    )

    if question:

        with st.spinner("Searching..."):

            response = st.session_state.qa_chain.invoke(question)

        st.subheader("Answer")

        st.write(response)

else:
    st.info("Please upload a PDF to begin.")