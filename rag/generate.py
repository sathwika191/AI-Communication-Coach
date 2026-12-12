
from ollama import chat

from rag.retrieve import retrieve_documents

MODEL_NAME = "qwen3:1.7b"


def generate_answer(question):

    # Step 1: Retrieve relevant documents
    results = retrieve_documents(question, top_k=2)

    documents = results["documents"][0]

    # Step 2: Combine retrieved chunks into context
    context = "\n\n".join(documents)

    # Step 3: Build the RAG prompt
    prompt = f"""
    You are a helpful communication coach.

    Answer the user's question using the
    knowledge provided below.

    Knowledge:
    {context}

    User Question:
    {question}

    Instructions:
    - Use the provided knowledge as your primary source.
    - Explain concepts clearly.
    - If the knowledge does not contain enough
      information, say so.
    - Do not invent information and claim it
      came from the knowledge.

    Answer:
    """

    # Step 4: Send prompt to Qwen
    response = chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        options={
            "temperature": 0.3,
            "num_predict": 300
        }
    )
    
    return {
        "answer": response["message"]["content"],
        "context": documents
    }


if __name__ == "__main__":

    question = "How should I structure my interview answer?"

    result = generate_answer(question)

    print("\nQuestion:")
    print(question)

    print("\nRetrieved Context:")

    for document in result["context"]:
        print("\n---")
        print(document)

    print("\nQwen's Answer:")
    print(result["answer"])
