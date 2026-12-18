import os
from dotenv import load_dotenv
from backend.src.vectorstore import FaissVectorStore
from langchain_groq import ChatGroq
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

class RAGSearch:
    def __init__(self, persist_dir: str = "faiss_store", embedding_model: str = "intfloat/multilingual-e5-base", llm_model: str = "openai/gpt-oss-120b"):
        self.vectorstore = FaissVectorStore(persist_dir, embedding_model)
        # Load or build vectorstore
        faiss_path = os.path.join(persist_dir, "faiss.index")
        meta_path = os.path.join(persist_dir, "metadata.pkl")
        if not (os.path.exists(faiss_path) and os.path.exists(meta_path)):
            from backend.src.data_loader import load_all_documents
            docs = load_all_documents("data")
            self.vectorstore.build_from_documents(docs)
        else:
            self.vectorstore.load()
        groq_api_key = os.getenv("GROQ_API_KEY")
        self.llm = ChatGroq(groq_api_key=groq_api_key, model_name=llm_model)
        print(f"[INFO] Groq LLM initialized: {llm_model}")

        
    def search_and_summarize(self, query: str, top_k: int = 5) -> str:
        results = self.vectorstore.query(query, top_k=top_k)
        context_parts = []
        sources = {}

        for i, result in enumerate(results, start=1):
            metadata = result.get("metadata")
            if not metadata:
                continue
            text = metadata.get("text", "")
            if not text:
                continue

            # Extract source information
            source_path = metadata.get("source", "Unknown source")
            filename = os.path.basename(source_path)
            page = metadata.get("page_label")

            if page is None:
                page = metadata.get("page")
                # Convert zero-based page index to page number
                if page is not None:
                    page = page + 1

            # Create source reference
            sources[i] = {"filename": filename,"page": page,"total_pages": metadata.get("total_pages")}

            context_parts.append(
                f"[Source {i}]\n"
                f"File: {filename}\n"
                f"Page: {page}\n"
                f"Content: {text}"
            )

        if not context_parts:
            return "No relevant documents found."

        context = "\n\n".join(context_parts)

        prompt = f"""
            You are a multilingual assistant specializing in
            Indian cooperative laws, rules and government schemes.

            Answer the user's question using ONLY the provided context.

            Question: {query}

            Context:
            {context}

            Instructions:
            1. Understand the question regardless of its language.
            2. Provide the answer in the SAME LANGUAGE as the user's question.
            3. Support English, Hindi, Marathi, Bengali, Tamil,
            Telugu, Gujarati, Kannada, Malayalam and Punjabi.
            4. Use only the provided context.
            5. Do not invent facts or information.
            6. Cite sources using references like [Source 1].
            7. If information is unavailable, clearly mention it.
            8. Preserve important legal and technical terms.
            Include their English equivalents in parentheses
            when helpful.

            Answer:
            """

        response = self.llm.invoke(prompt)
        answer = response.content

        # Format source information
        source_output = "\n\nSources:\n"
        for source_id, info in sources.items():
            source_output += (
                f"\n[{source_id}] {info['filename']}"
                f" | Page: {info['page']}"
            )
        return answer + source_output