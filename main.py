from src.search import RAGSearch

def main():
    print("=" * 60)
    print("       RAG DOCUMENT QUESTION ANSWERING SYSTEM")
    print("=" * 60)

    # Initialize RAG search
    rag = RAGSearch()

    while True:
        query = input("\nEnter your question (or type 'exit' to quit): ")

        if query.lower() == "exit":
            print("Exiting RAG system...")
            break

        if not query.strip():
            print("Please enter a valid question.")
            continue

        print("\nSearching documents and generating answer...\n")

        try:
            answer = rag.search_and_summarize(query, top_k=5)

            print("-" * 60)
            print("ANSWER")
            print("-" * 60)
            print(answer)
            print("-" * 60)

        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
