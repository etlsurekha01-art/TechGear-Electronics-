"""
Interactive RAG Query System for TechGear Electronics

This script provides an interactive interface to query the RAG system.
Run this after executing process_documents.py to create the vector store.

Usage: python interactive_rag.py
"""

import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
import google.generativeai as genai

# Load environment variables
load_dotenv()

def initialize_rag_system():
    """Initialize the RAG system components."""
    print("🔧 Initializing RAG system...")
    
    # Get API key
    google_api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("Gemini_API_KEY")
    
    if not google_api_key:
        raise ValueError("❌ API key not found in .env file")
    
    # Load embeddings
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/embedding-001",
        google_api_key=google_api_key
    )
    
    # Load vector store
    vectorstore = Chroma(
        persist_directory="./chroma_db",
        embedding_function=embeddings
    )
    
    # Create retriever
    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 2}
    )
    
    # Configure Gemini
    genai.configure(api_key=google_api_key)
    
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
    
    print("✅ RAG system initialized successfully!\n")
    return model, retriever

def query_rag(model, retriever, question, show_sources=True):
    """Query the RAG system."""
    # Retrieve documents
    docs = retriever.invoke(question)
    
    # Format context
    context = "\n\n".join([doc.page_content for doc in docs])
    
    # Create prompt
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
    
    # Display answer
    print(f"\n💬 Answer:\n{answer}\n")
    
    # Optionally show sources
    if show_sources:
        print("📚 Sources:")
        for i, doc in enumerate(docs, 1):
            print(f"\n  [{i}] {doc.page_content[:100]}...")
    
    return answer

def main():
    """Main interactive loop."""
    print("=" * 80)
    print("🏪 TechGear Electronics - Interactive RAG Customer Support")
    print("=" * 80)
    print()
    
    try:
        model, retriever = initialize_rag_system()
    except Exception as e:
        print(f"❌ Error initializing system: {e}")
        return
    
    print("💡 Tips:")
    print("   - Ask about product prices, features, or warranties")
    print("   - Inquire about return policy or support contact")
    print("   - Type 'sources on/off' to toggle source display")
    print("   - Type 'examples' to see example queries")
    print("   - Type 'quit' or 'exit' to end session")
    print()
    print("-" * 80)
    
    show_sources = True
    
    while True:
        try:
            # Get user input
            question = input("\n❓ Your question: ").strip()
            
            # Check for commands
            if question.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Thank you for using TechGear Support! Goodbye!")
                break
            
            if question.lower() == 'sources on':
                show_sources = True
                print("✅ Source display enabled")
                continue
            
            if question.lower() == 'sources off':
                show_sources = False
                print("✅ Source display disabled")
                continue
            
            if question.lower() == 'examples':
                print("\n📋 Example queries:")
                print("   1. What is the price of SmartWatch Pro X?")
                print("   2. Tell me about the warranty on Wireless Earbuds Elite")
                print("   3. What is the return policy?")
                print("   4. What are the features of Power Bank Ultra?")
                print("   5. How can I contact customer support?")
                print("   6. Do you sell laptops?")
                continue
            
            if not question:
                print("⚠️  Please enter a question")
                continue
            
            # Process query
            query_rag(model, retriever, question, show_sources)
            
        except KeyboardInterrupt:
            print("\n\n👋 Session interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Please try again or type 'quit' to exit.")

if __name__ == "__main__":
    main()
