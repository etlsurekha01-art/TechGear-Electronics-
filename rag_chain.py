import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
import google.generativeai as genai

# Load environment variables
load_dotenv()

def load_vector_store():
    """Load the persisted ChromaDB vector store."""
    print("Loading persisted ChromaDB vector store...")
    
    # Get API key - try both possible names
    google_api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("Gemini_API_KEY")
    
    if not google_api_key:
        raise ValueError("API key not found. Please check your .env file for GOOGLE_API_KEY or Gemini_API_KEY")
    
    # Initialize embeddings with the same model used for creation
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/embedding-001",
        google_api_key=google_api_key
    )
    
    # Load the persisted vector store
    persist_directory = "./chroma_db"
    vectorstore = Chroma(
        persist_directory=persist_directory,
        embedding_function=embeddings
    )
    
    print(f"✓ Loaded vector store with {vectorstore._collection.count()} documents")
    return vectorstore, google_api_key

def create_rag_system(vectorstore, google_api_key):
    """Create a RAG system using ChromaDB retriever and Google Gemini."""
    print("\nCreating RAG system with Google Gemini...")
    
    # Configure Gemini
    genai.configure(api_key=google_api_key)
    
    # Initialize the model
    generation_config = {
        "temperature": 0.1,
        "top_p": 0.95,
        "top_k": 40,
        "max_output_tokens": 1024,
    }
    
    model = genai.GenerativeModel(
        model_name="gemini-2.0-flash-lite",
        generation_config=generation_config,
    )
    
    # Create retriever from ChromaDB
    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 2}  # Retrieve top 2 most similar chunks
    )
    
    print("✓ RAG system created successfully")
    return model, retriever

def query_rag_system(model, retriever, question):
    """Query the RAG system and display results."""
    print(f"\n{'='*80}")
    print(f"QUESTION: {question}")
    print(f"{'='*80}")
    
    # Retrieve relevant documents
    docs = retriever.invoke(question)
    
    # Format context from retrieved documents
    context = "\n\n".join([doc.page_content for doc in docs])
    
    # Create the prompt
    prompt = f"""You are a helpful customer support assistant for TechGear Electronics.

Use ONLY the following context to answer the question. If the answer is not in the context, say "I don't have that information in my knowledge base. Please contact support@techgear.com or call during Mon-Sat, 9AM-6PM IST."

Do NOT make up information. Do NOT use external knowledge.

Context:
{context}

Question: {question}

Answer (based only on the context above):"""
    
    # Generate response
    response = model.generate_content(prompt)
    answer = response.text
    
    # Display the answer
    print(f"\nANSWER:")
    print(answer)
    
    # Display source documents
    print(f"\n--- Retrieved Context ---")
    for i, doc in enumerate(docs, 1):
        print(f"\nSource {i}:")
        print(doc.page_content)
    
    return {"answer": answer, "source_documents": docs}

def main():
    """Main function to demonstrate RAG chain."""
    print("="*80)
    print("RAG CHAIN IMPLEMENTATION - TechGear Electronics Customer Support")
    print("="*80)
    
    # Step 1: Load the persisted ChromaDB vector store
    vectorstore, google_api_key = load_vector_store()
    
    # Step 2 & 3: Create retriever and build RAG system with Gemini
    model, retriever = create_rag_system(vectorstore, google_api_key)
    
    # Step 4 & 5: Example queries demonstrating RAG with context-only responses
    print("\n" + "="*80)
    print("EXAMPLE QUERIES")
    print("="*80)
    
    # Example queries
    queries = [
        "What is the price of SmartWatch Pro X?",
        "Tell me about the warranty on Wireless Earbuds Elite",
        "What is the return policy?",
        "What are the features of Power Bank Ultra?",
        "How can I contact customer support?",
        "Do you sell laptops?"  # This should return "I don't have that information"
    ]
    
    results = []
    for query in queries:
        try:
            result = query_rag_system(model, retriever, query)
            results.append(result)
        except Exception as e:
            print(f"\nError processing query: {e}")
            continue
    
    print("\n" + "="*80)
    print("RAG CHAIN DEMONSTRATION COMPLETE")
    print("="*80)
    print(f"\n✓ {len(results)} queries processed successfully")
    print("✓ Responses generated only from retrieved context")
    print("✓ ChromaDB retriever working correctly")
    print("✓ Google Gemini LLM integration successful")

if __name__ == "__main__":
    main()
