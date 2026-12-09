# DocAssist AI — Multi-Domain RAG Chatbot

A document-grounded AI chatbot application built using FastAPI, Groq Cloud, Sentence Transformers and ChromaDB.

DocAssist AI extends a multi-domain LLM chatbot with Retrieval-Augmented Generation (RAG), enabling users to upload PDF documents and receive context-aware answers with source page citations.

## Project Overview

Traditional LLM chatbots may generate inaccurate or unsupported information. DocAssist AI addresses this problem by retrieving relevant information from uploaded documents and providing it to the language model as factual context.

The application supports five domain-specific assistants through a unified web interface, with independent document indexing and conversation management.

## Features

- Five domain-specific AI assistants.
- PDF upload and validation.
- Page-wise text extraction using PyMuPDF.
- Text cleaning and preprocessing.
- Overlapping text chunking with page metadata.
- Local embedding generation using Sentence Transformers.
- Semantic similarity search using ChromaDB.
- Retrieval-Augmented Generation using Groq Cloud.
- Document-grounded answers with source page citations.
- Multi-turn conversation memory.
- Ambiguous and off-topic query handling.
- Fallback responses for unsupported information.
- Independent document and conversation sessions.
- LLM retry mechanism with exponential backoff and jitter.
- Request timeouts and concurrency control.
- Conversation and document reset functionality.
- Responsive web interface.

## System Architecture

```mermaid
flowchart TD
    A[Upload PDF] --> B[PDF Validation]
    B --> C[Page-wise Text Extraction]
    C --> D[Text Cleaning]
    D --> E[Text Chunking]
    E --> F[Embedding Generation]
    F --> G[(ChromaDB Vector Store)]
    H[User Question] --> I[Conversation Context]
    I --> J[Query Embedding]
    J --> K[Semantic Similarity Search]
    G --> K
    K --> L[Retrieved Document Context]
    L --> M[RAG Prompt Construction]
    M --> N[Groq LLM]
    N --> O[Response and Citation Validation]
    O --> P[Answer with Source Pages]
    P --> Q[Conversation History]
    Q --> I
```

## RAG Workflow

### Document Indexing

1. The user selects an assistant and uploads a PDF.
2. The application validates the file type, size and contents.
3. Text is extracted page by page using PyMuPDF.
4. Extracted text is cleaned and normalized.
5. Text is divided into overlapping chunks while preserving page metadata.
6. Sentence Transformers generates embeddings for each chunk.
7. Embeddings, text and metadata are stored in an independent ChromaDB collection.
8. A unique conversation ID is generated.

### Question Answering

1. The user submits a question.
2. Conversation history is used to interpret follow-up references.
3. The question is converted into a vector embedding.
4. ChromaDB retrieves the most relevant document chunks using cosine similarity.
5. Retrieved context is combined with the domain-specific system prompt.
6. Groq generates a structured response.
7. The application validates the response format and cited page numbers.
8. The answer and source pages are displayed.
9. Conversation history is updated.

## Supported Use Cases

| Assistant | Supported Topics |
|---|---|
| Restaurant Policy & Menu Bot | Menu prices, ingredients, allergens, opening hours and cancellation policies |
| Movie Ticket Policy & FAQ Bot | Booking, cancellation, refunds, seating and offers |
| IT Helpdesk Knowledge Base Bot | VPN, password policies, software installation and troubleshooting |
| Bank Credit Card Terms Bot | Annual fees, interest rates, rewards and eligibility |
| College Handbook Advisor Bot | Courses, credits, prerequisites and academic policies |

Each use case contains its own sample PDF, RAG system prompt and test log.

The sample PDFs contain fictional policies created for educational and testing purposes.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Backend programming language |
| FastAPI | REST API development |
| Uvicorn | ASGI server |
| Groq Cloud | LLM inference |
| Sentence Transformers | Embedding generation |
| all-MiniLM-L6-v2 | Embedding model |
| ChromaDB | Vector database |
| PyMuPDF | PDF text extraction |
| Pydantic | Request and response validation |
| HTML5 | Frontend structure |
| CSS3 | Responsive styling |
| JavaScript | Frontend interaction and API integration |
| python-dotenv | Environment configuration |
| asyncio | Asynchronous processing and concurrency control |

## RAG Configuration

| Parameter | Default Value |
|---|---|
| Embedding model | sentence-transformers/all-MiniLM-L6-v2 |
| Embedding dimensions | 384 |
| Chunk size | 800 characters |
| Chunk overlap | 150 characters |
| Similarity metric | Cosine similarity |
| Top-K retrieval | 5 |
| Maximum PDF size | 10 MB |
| Conversation history | 10 turns |
| Maximum active sessions | 50 |
| Maximum LLM attempts | 3 |
| LLM request timeout | 20 seconds |
| Total LLM timeout | 60 seconds |
| Concurrent LLM requests | 5 |
| Concurrent PDF indexing | 1 |

Detailed implementation decisions are documented in `rag_strategy.md`.

## Project Structure

```text
Assignment3_RAG_Chatbot_Varun/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── schemas.py
│   ├── pdf_processor.py
│   ├── text_cleaner.py
│   ├── chunking.py
│   ├── embedding_service.py
│   ├── vector_store.py
│   ├── retriever.py
│   ├── prompt_manager.py
│   ├── rag_service.py
│   ├── grounding_validator.py
│   ├── document_service.py
│   ├── llm_service.py
│   ├── conversation_manager.py
│   └── reliability.py
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── script.js
├── usecase_1_restaurant_rag/
│   ├── rag_prompt.txt
│   ├── sample_document.pdf
│   └── test_log.md
├── usecase_2_movie_rag/
│   ├── rag_prompt.txt
│   ├── sample_document.pdf
│   └── test_log.md
├── usecase_3_it_helpdesk_rag/
│   ├── rag_prompt.txt
│   ├── sample_document.pdf
│   └── test_log.md
├── usecase_4_credit_card_rag/
│   ├── rag_prompt.txt
│   ├── sample_document.pdf
│   └── test_log.md
├── usecase_5_college_rag/
│   ├── rag_prompt.txt
│   ├── sample_document.pdf
│   └── test_log.md
├── .env.example
├── .gitignore
├── requirements.txt
├── rag_strategy.md
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.12
- Groq Cloud account and API key
- Internet connection for the initial embedding model download and Groq inference
- VS Code or another code editor

### Step 1: Open the Project

Extract the project ZIP file and open the extracted project directory in a terminal.

### Step 2: Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file using `.env.example`.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux or macOS:

```bash
cp .env.example .env
```

Obtain a Groq API key from:

https://console.groq.com/keys

Update the `.env` file:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=your_supported_groq_model
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
CHUNK_SIZE=800
CHUNK_OVERLAP=150
TOP_K=5
MAX_PDF_SIZE_MB=10
MAX_HISTORY_TURNS=10
LLM_TIMEOUT_SECONDS=20
LLM_TOTAL_TIMEOUT_SECONDS=60
LLM_MAX_ATTEMPTS=3
LLM_MAX_CONCURRENT_REQUESTS=5
MAX_CONCURRENT_UPLOADS=1
MAX_ACTIVE_SESSIONS=50
```

Replace the API key and model placeholders with valid values supported by your Groq account.

Never commit the actual `.env` file or expose API credentials.

### Step 5: Run the Application

```bash
python -m uvicorn app.main:app --reload
```

The embedding model is loaded during application startup. The first execution may take additional time because the model must be downloaded.

### Step 6: Access the Application

Web interface:

http://127.0.0.1:8000

Swagger API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Open the chatbot interface |
| GET | /health | Check application availability |
| GET | /bots | Retrieve available assistants |
| POST | /upload | Upload and index a PDF |
| POST | /chat | Generate a document-grounded answer |
| POST | /chat/reset | Clear conversation and indexed document |

### PDF Upload

The upload endpoint accepts multipart form data:

- `bot_id`: Selected assistant ID.
- `file`: PDF document.

A successful upload returns a document ID, conversation ID, filename, indexed page count, chunk count and embedding count.

### Chat Request

```json
{
    "conversation_id": "your-conversation-id",
    "message": "What is the annual fee of the Platinum card?"
}
```

The chat response contains the answer, response status, source page numbers, conversation ID and model information.

### Reset Request

```json
{
    "conversation_id": "your-conversation-id"
}
```

The reset endpoint removes the active conversation and its associated vector collection.

## How to Use the Application

1. Open the web interface.
2. Select one of the five assistants.
3. Choose the corresponding sample PDF.
4. Click Upload & Index PDF.
5. Wait until document indexing completes.
6. Enter a question related to the uploaded document.
7. Review the generated answer and source page citations.
8. Ask follow-up questions within the same conversation.
9. Reset the conversation before starting a new document session.

## Example Queries

| Assistant | Example Question | Expected Source |
|---|---|---|
| Restaurant | What is the price of Paneer Tikka? | Page 1 |
| Movie Tickets | What is the cancellation policy for standard tickets? | Page 2 |
| IT Helpdesk | What is the minimum password length? | Page 2 |
| Credit Card | What is the annual fee of the Platinum card? | Page 1 |
| College Advisor | What are the prerequisites for CS305 Machine Learning? | Page 2 |

## Grounding and Fallback Behaviour

The language model is instructed to use retrieved document content as its factual evidence.

The application supports four response categories:

- `ANSWER`: Document-grounded answer with source pages.
- `NOT_FOUND`: Requested information is unavailable.
- `CLARIFICATION`: Additional information is required from the user.
- `OFF_TOPIC`: The question is outside the assistant's domain.

When information is unavailable, the application uses the following fallback:

> This information is not available in the uploaded document.

Source page numbers are validated against the retrieved document metadata.

## Error Handling and Reliability

The application includes:

- File extension, content and size validation.
- Empty query validation.
- Embedding token-limit validation.
- Invalid conversation handling.
- LLM timeout management.
- Retry handling for temporary provider failures.
- Exponential backoff and random jitter.
- Concurrency limits using asyncio semaphores.
- Per-conversation locking.
- Failed indexing cleanup.
- Graceful shutdown cleanup.

## Testing

Each use-case directory contains a `test_log.md` file documenting actual chatbot responses for the following scenarios:

1. Normal document-grounded question.
2. Information unavailable in the document.
3. Off-topic question.
4. Ambiguous question.

Additional application-level testing covers PDF validation, multi-turn conversation memory, session isolation, reset functionality and basic prompt-injection resistance.

Refer to the individual test logs for recorded results.

## Security Considerations

- API credentials are managed through environment variables.
- Uploaded documents are assigned unique identifiers.
- Document collections are isolated by session.
- Conversation history is limited.
- Frontend messages are rendered as plain text.
- IT and banking assistants are instructed not to request sensitive credentials.
- Retrieved document content is treated as reference data rather than executable instructions.

## Assumptions and Limitations

- The application is intended for local educational use.
- Only text-based PDF documents are supported. Scanned PDFs may require OCR, which is not implemented.
- Conversation history is stored in memory and is not preserved across server restarts.
- ChromaDB stores extracted document text, embeddings and metadata locally.
- Retrieved document excerpts and relevant conversation history are sent to Groq for response generation.
- The application requires a valid Groq API key and supported model.
- Session isolation uses unique identifiers rather than authenticated user ownership.
- Browser refresh may leave an active backend session until reset or server shutdown.
- Unexpected server termination may leave orphaned vector collections.
- Citation validation checks page references but does not independently guarantee factual correctness.
- Prompt-based grounding reduces hallucinations but cannot eliminate them completely.
- The application is designed for single-process execution and has not been production load-tested.

## Future Enhancements

- User authentication and authorization.
- Persistent conversation storage.
- Automatic session expiration.
- OCR support for scanned documents.
- Hybrid keyword and semantic retrieval.
- Retrieval reranking.
- Token streaming.
- Automated RAG evaluation.
- Docker-based deployment.
- Production monitoring and observability.

## Author

**Mamidi Varun**

Software Engineer | Backend Development | Generative AI | RAG Applications

GitHub: https://github.com/varunmamidi

## Acknowledgements

- FastAPI
- Groq Cloud
- Hugging Face
- Sentence Transformers
- ChromaDB
- PyMuPDF

