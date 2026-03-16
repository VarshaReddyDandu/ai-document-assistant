# AI Document Assistant

An AI-powered application that allows users to upload PDF documents and ask questions about their content.

## Features

- Upload PDF documents
- Semantic search inside documents
- AI-powered question answering
- Document summarization
- Source citation for answers

## Tech Stack

- Python
- Streamlit
- Sentence Transformers
- ChromaDB
- Ollama (Llama3)

## How It Works

1. Upload a PDF
2. The document is split into chunks
3. Chunks are converted into embeddings
4. Stored in a vector database
5. User questions retrieve relevant chunks
6. Llama3 generates the final answer

## Run Locally

Install dependencies:

pip install -r requirements.txt

Run the app:

streamlit run app.py

## Example Questions

- What is this document about?
- Summarize the document
- What is the appointment date?
- What is the receipt number?