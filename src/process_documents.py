import os
from dotenv import load_dotenv
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

# Load environment variables
load_dotenv()

def main():
    # Step 1: Load the text file using LangChain document loader
    print("Loading document...")
    loader = TextLoader("data/product_info.txt", encoding="utf-8")
    documents = loader.load()
    print(f"Loaded {len(documents)} document(s)")
    
    # Step 2: Split the content into chunks using RecursiveCharacterTextSplitter
    print("\nSplitting documents into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Created {len(chunks)} chunks")
    
    # Display chunk information
    for i, chunk in enumerate(chunks):
        print(f"\nChunk {i+1}:")
        print(f"Content preview: {chunk.page_content[:100]}...")
    
    # Step 3: Generate embeddings using Gemini (Google Generative AI)
    print("\n\nGenerating embeddings using Gemini...")
    google_api_key = os.getenv("GOOGLE_API_KEY")
    
    if not google_api_key:
        raise ValueError("GOOGLE_API_KEY not found in .env file")
    
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/embedding-001",
        google_api_key=google_api_key
    )
    
    # Step 4 & 5: Store embeddings in ChromaDB and persist locally
    print("Storing embeddings in ChromaDB...")
    persist_directory = "./chroma_db"
    
    # Create vector store with persistence
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_directory
    )
    
    print(f"\n✓ Successfully created and persisted vector database at: {persist_directory}")
    print(f"✓ Total documents in database: {vectorstore._collection.count()}")
    
    # Test the vector store with a sample query
    print("\n--- Testing Vector Store ---")
    query = "What is the price of SmartWatch?"
    results = vectorstore.similarity_search(query, k=2)
    print(f"\nQuery: '{query}'")
    print(f"Top {len(results)} results:")
    for i, doc in enumerate(results, 1):
        print(f"\nResult {i}:")
        print(doc.page_content)

if __name__ == "__main__":
    main()
