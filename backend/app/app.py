from backend.src.data_loader import load_all_documents
from backend.src.vectorstore import FaissVectorStore

docs = load_all_documents("data")

store = FaissVectorStore("faiss_store")
store.build_from_documents(docs)