import streamlit as st
import os

os.environ["TOKENIZERS_PARALLELISM"] = "false"

from modules.loader import load_pdfs
from modules.chunker import chunk_pages
from modules.embeddings import load_embedding_model, embed_texts
from modules.vectordb import get_collection, reset_collection, add_chunks, search_collection
from modules.llm import ask_llama_stream
from modules.extractor import extract_fields


st.set_page_config(page_title="AI Document Assistant", layout="wide")

st.title("📄 AI Document Assistant")


embedding_model = load_embedding_model()

client, collection = get_collection()


if "messages" not in st.session_state:
    st.session_state.messages = []

if "indexed" not in st.session_state:
    st.session_state.indexed = False

if "docs_loaded" not in st.session_state:
    st.session_state.docs_loaded = []


# Sidebar
st.sidebar.header("Controls")

model_name = st.sidebar.selectbox(
    "Select LLM Model",
    ["llama3", "mistral", "phi3"]
)

if st.sidebar.button("Reset Knowledge Base"):

    collection = reset_collection(client)

    st.session_state.messages = []
    st.session_state.indexed = False
    st.session_state.docs_loaded = []

    st.sidebar.success("Knowledge base reset")

if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []


st.sidebar.markdown("---")

if st.session_state.docs_loaded:

    st.sidebar.subheader("Loaded Documents")

    for doc in st.session_state.docs_loaded:
        st.sidebar.write("📄", doc)


# Upload
uploaded_files = st.file_uploader(
    "Upload PDF documents",
    type="pdf",
    accept_multiple_files=True
)


# Show uploaded docs
if uploaded_files:

    st.subheader("Uploaded Documents")

    for file in uploaded_files:

        st.write(f"📄 {file.name}")

        pdf_bytes = file.read()

        st.download_button(
            label=f"Download {file.name}",
            data=pdf_bytes,
            file_name=file.name
        )

        if file.name not in st.session_state.docs_loaded:
            st.session_state.docs_loaded.append(file.name)


# Index
if uploaded_files and not st.session_state.indexed:

    with st.spinner("Indexing documents..."):

        pages = load_pdfs(uploaded_files)

        chunks = chunk_pages(
            pages,
            chunk_size=800,
            overlap=200
        )

        texts = [chunk["text"] for chunk in chunks]

        embeddings = embed_texts(embedding_model, texts)

        collection = reset_collection(client)

        add_chunks(collection, chunks, embeddings)

        st.session_state.indexed = True

    st.success("Documents indexed successfully.")


# Document search
search = st.text_input("Search inside documents")

if search:

    query_embedding = embed_texts(
        embedding_model,
        [search]
    )[0]

    results = search_collection(
        collection,
        query_embedding,
        n_results=3
    )

    st.markdown("### Search Results")

    for doc in results["documents"][0]:
        st.write(doc[:400])


# Chat history
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


question = st.chat_input("Ask something about your documents")


if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            search_query = question

            if "appointment" in question.lower():
                search_query += " appointment interview biometrics schedule date"

            if "receipt" in question.lower():
                search_query += " receipt number case number"

            query_embedding = embed_texts(
                embedding_model,
                [search_query]
            )[0]

            results = search_collection(
                collection,
                query_embedding,
                n_results=5
            )

            docs = results["documents"][0]
            metas = results["metadatas"][0]

            context = "\n\n".join(docs)

            fields = extract_fields(context)

            if fields:

                st.markdown("### Extracted Information")

                col1, col2 = st.columns(2)

                for i, (k, v) in enumerate(fields.items()):

                    if i % 2 == 0:
                        col1.metric(k, v)
                    else:
                        col2.metric(k, v)

            stream = ask_llama_stream(
                context,
                question,
                model_name
            )

            answer = ""

            placeholder = st.empty()

            for chunk in stream:

                token = chunk["message"]["content"]

                answer += token

                placeholder.markdown(answer)

            st.markdown("### Sources")

            shown = set()

            for meta in metas:

                src = f'{meta["source"]} (Page {meta["page"]})'

                if src not in shown:

                    st.markdown(f"- {src}")

                    shown.add(src)

            with st.expander("Retrieved Context"):

                for doc, meta in zip(docs, metas):

                    st.markdown(
                        f'**{meta["source"]} - Page {meta["page"]}**'
                    )

                    st.write(doc)

            st.download_button(
                "Download Answer",
                answer,
                file_name="response.txt"
            )

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })


# Document summary
if st.sidebar.button("Summarize Document"):

    docs = collection.get()["documents"]

    context = "\n".join(docs[:10])

    stream = ask_llama_stream(
        context,
        "Summarize this document",
        model_name
    )

    summary = ""

    for chunk in stream:
        summary += chunk["message"]["content"]

    st.markdown("### Document Summary")

    st.write(summary)