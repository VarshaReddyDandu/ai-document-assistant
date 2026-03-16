import chromadb
from chromadb.config import Settings


def get_collection():

    client = chromadb.Client(
        Settings(
            persist_directory="./vector_db"
        )
    )

    try:
        collection = client.get_collection("docs")
    except:
        collection = client.create_collection("docs")

    return client, collection


def reset_collection(client):

    try:
        client.delete_collection("docs")
    except:
        pass

    return client.create_collection("docs")


def add_chunks(collection, chunks, embeddings):

    for i, chunk in enumerate(chunks):

        collection.add(
            documents=[chunk["text"]],
            embeddings=[embeddings[i]],
            metadatas=[{
                "source": chunk["source"],
                "page": chunk["page"]
            }],
            ids=[str(i)]
        )


def search_collection(collection, query_embedding, n_results=5):

    return collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )