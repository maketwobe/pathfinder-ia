from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import TextLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
import os

CHROMA_PATH = "vector_store"
DATA_PAHT = "knowledge_base"

def create_vector_db():
    # Load documents from documents folder
    loaders = [
        TextLoader(os.path.join(DATA_PAHT, "level1_agents_trails.md"), encoding="utf8"),
        TextLoader(os.path.join(DATA_PAHT, "level2_agents_trails.md"), encoding="utf8"),
        TextLoader(os.path.join(DATA_PAHT, "level3_agents_trails.md"), encoding="utf8"),    
    ]

    documents = []
    for loader in loaders:
        documents.extend(loader.load())

    # Split documents into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, 
        chunk_overlap=200, 
        length_function=len
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Number of chunks: {len(chunks)}")

    # Use the free embedding model from HuggingFace
    embedding_function = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    # Create vector database
    vector_store = Chroma.from_documents(
        chunks,
        embedding_function,
        persist_directory=CHROMA_PATH
    )
    vector_store.persist()
    print("Vector database created and persisted.")

if __name__ == "__main__":
    create_vector_db()