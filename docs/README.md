# TechGear Electronics RAG Customer Support System

This project implements a Retrieval-Augmented Generation (RAG) system for customer support using ChromaDB for vector storage and Google Gemini for response generation.

## Project Structure

```
Customer_support/
├── product_info.txt          # Product catalog data
├── .env                       # Environment variables (API keys)
├── process_documents.py       # Document loading and embedding script
├── rag_chain.py               # RAG implementation
├── requirements.txt           # Python dependencies
├── chroma_db/                 # Persisted vector database
└── README.md                  # This file
```

## Features

### Task 1: Document Processing and Vector Store Creation
- **Document Loading**: Uses LangChain's TextLoader to load product information
- **Text Splitting**: RecursiveCharacterTextSplitter breaks content into chunks (500 chars with 50 overlap)
- **Embeddings**: Google Gemini embedding model (`models/embedding-001`)
- **Vector Store**: ChromaDB for efficient similarity search
- **Persistence**: Local storage in `./chroma_db` directory

### Task 2: RAG Chain Implementation
- **Vector Store Loading**: Loads persisted ChromaDB
- **Retriever**: Configurable similarity search (k=2 by default)
- **LLM Integration**: Google Gemini (`gemini-pro` model)
- **Context-Only Responses**: Custom prompt ensures answers come only from retrieved documents
- **Source Tracking**: Displays retrieved context with each answer

## Installation

### Prerequisites
- Python 3.8+
- Valid Google Gemini API key

### Setup

1. Clone or navigate to the project directory:
```bash
cd /home/labuser/Customer_support
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure API Key:
Edit `.env` file and add your Google API key:
```
GOOGLE_API_KEY=your_api_key_here
```
or
```
Gemini_API_KEY=your_api_key_here
```

## Usage

### Step 1: Process Documents and Create Vector Store

Run the document processing script:
```bash
python process_documents.py
```

**What it does:**
- Loads `product_info.txt`
- Splits content into manageable chunks
- Generates embeddings using Gemini
- Stores embeddings in ChromaDB
- Persists database to `./chroma_db`

**Output:**
```
Loading document...
Loaded 1 document(s)

Splitting documents into chunks...
Created 2 chunks

Generating embeddings using Gemini...
Storing embeddings in ChromaDB...

✓ Successfully created and persisted vector database at: ./chroma_db
✓ Total documents in database: 2
```

### Step 2: Run RAG Chain

Execute the RAG chain script:
```bash
python rag_chain.py
```

**What it does:**
- Loads the persisted ChromaDB vector store
- Creates a retriever for similarity search
- Initializes Google Gemini LLM
- Processes example queries
- Generates context-aware responses

**Example Queries:**
1. What is the price of SmartWatch Pro X?
2. Tell me about the warranty on Wireless Earbuds Elite
3. What is the return policy?
4. What are the features of Power Bank Ultra?
5. How can I contact customer support?
6. Do you sell laptops? (Tests out-of-context handling)

**Expected Output Format:**
```
================================================================================
QUESTION: What is the price of SmartWatch Pro X?
================================================================================

ANSWER:
The SmartWatch Pro X costs ₹15,999.

--- Retrieved Context ---

Source 1:
Product: SmartWatch Pro X
Price: ₹15,999 | Features: Heart rate, GPS, 7-day battery, water resistant 50m
Warranty: 1 year standard, 2 years extended (₹1,999)
...
```

## RAG Chain Architecture

### Components

1. **Document Loader** (`TextLoader`)
   - Loads text files with proper encoding
   - Handles product catalogs and support documentation

2. **Text Splitter** (`RecursiveCharacterTextSplitter`)
   - Chunk size: 500 characters
   - Overlap: 50 characters
   - Preserves context across chunks

3. **Embeddings** (`GoogleGenerativeAIEmbeddings`)
   - Model: `models/embedding-001`
   - Converts text to vector representations
   - Enables semantic search

4. **Vector Store** (`Chroma`)
   - Fast similarity search
   - Persistent local storage
   - Efficient retrieval

5. **Retriever**
   - Search type: Similarity
   - Top-k results: 2 documents
   - Returns most relevant context

6. **LLM** (`Google Gemini`)
   - Model: `gemini-pro`
   - Temperature: 0.1 (factual responses)
   - Context-aware generation

### RAG Process Flow

```
User Query
    ↓
Retriever (ChromaDB)
    ↓
Top-K Similar Documents
    ↓
Context Assembly
    ↓
Prompt Template (with context)
    ↓
Google Gemini LLM
    ↓
Generated Answer (context-only)
    ↓
Response + Sources
```

## Key Features

### 1. Context-Only Responses
The system uses a carefully crafted prompt template that:
- Instructs the LLM to use ONLY the provided context
- Explicitly prohibits making up information
- Provides fallback response for out-of-scope queries

### 2. Source Tracking
Every response includes:
- The generated answer
- Retrieved source documents
- Full context used for generation

### 3. Persistent Storage
- Vector database persists locally
- No need to reprocess documents
- Fast startup times for subsequent runs

### 4. Error Handling
- Validates API keys
- Handles missing documents gracefully
- Provides informative error messages

## Product Catalog

The system contains information about:

**SmartWatch Pro X**
- Price: ₹15,999
- Features: Heart rate, GPS, 7-day battery, water resistant 50m
- Warranty: 1 year standard, 2 years extended (₹1,999)

**Wireless Earbuds Elite**
- Price: ₹4,999
- Features: ANC, 24-hour battery, Bluetooth 5.2
- Warranty: 6 months

**Power Bank Ultra 20000mAh**
- Price: ₹2,499
- Features: Fast charging 22.5W, USB-C & USB-A
- Warranty: 1 year

**Support Information**
- Return Policy: 7-day no-questions-asked, refund in 5-7 business days
- Support Hours: Mon-Sat, 9AM-6PM IST
- Contact: support@techgear.com

## Dependencies

```
langchain - LangChain framework
langchain-community - Community integrations
langchain-text-splitters - Text splitting utilities
langchain-google-genai - Google Gemini integration
langchain-core - Core LangChain functionality
chromadb - Vector database
python-dotenv - Environment variable management
google-generativeai - Google Gemini SDK
```

## Configuration

### Environment Variables
- `GOOGLE_API_KEY` or `Gemini_API_KEY`: Google Gemini API key

### Retriever Settings (in `rag_chain.py`)
```python
retriever = vectorstore.as_retriever(
    search_type="similarity",  # or "mmr" for Max Marginal Relevance
    search_kwargs={"k": 2}     # Number of documents to retrieve
)
```

### LLM Settings
```python
generation_config = {
    "temperature": 0.1,         # Low = more factual
    "top_p": 0.95,
    "top_k": 40,
    "max_output_tokens": 1024,
}
```

## Troubleshooting

### API Key Issues
**Error**: `API key not found`
**Solution**: Ensure `.env` file exists with valid `GOOGLE_API_KEY` or `Gemini_API_KEY`

### Model Not Found Errors
**Error**: `models/gemini-pro is not found`
**Solution**: Check if your API key is valid and has access to the Gemini API

### ChromaDB Not Found
**Error**: `chroma_db directory not found`
**Solution**: Run `process_documents.py` first to create the vector store

### Import Errors
**Error**: `ModuleNotFoundError`
**Solution**: Install all dependencies: `pip install -r requirements.txt`

## Advanced Usage

### Adding New Products

1. Edit `product_info.txt` and add product information
2. Re-run `python process_documents.py` to update embeddings
3. The vector store will be recreated with new data

### Customizing Responses

Modify the prompt template in `rag_chain.py`:
```python
prompt = f"""Your custom instructions here...

Context:
{context}

Question: {question}

Answer:"""
```

### Adjusting Retrieval

Change the number of retrieved documents:
```python
retriever = vectorstore.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 3}  # Retrieve top 3 instead of 2
)
```

## Notes

- **No Hardcoded Answers**: All responses are generated dynamically from retrieved context
- **Semantic Search**: Uses embeddings for intelligent document retrieval
- **Scalable**: Can handle large product catalogs with minimal changes
- **Maintainable**: Clear separation between data, processing, and retrieval

## Future Enhancements

- Add conversation memory for multi-turn dialogues
- Implement hybrid search (semantic + keyword)
- Add support for multiple document types (PDF, CSV, JSON)
- Create web interface for queries
- Add analytics and logging
- Implement caching for common queries

## License

This project is for educational and demonstration purposes.

---

**Note**: Ensure you have a valid Google Gemini API key for the system to work properly. The provided key in this demo may be expired or have usage limits.
