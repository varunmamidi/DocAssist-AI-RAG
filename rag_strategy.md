# RAG Strategy Documentation

## 1. Objective

The objective of this Retrieval-Augmented Generation (RAG) strategy is to generate accurate, relevant and document-grounded responses from uploaded PDF documents while preserving source page references and supporting multi-turn conversations.

## 2. PDF Extraction and Preprocessing

**Library:** PyMuPDF

PDF documents are validated before processing. Text is extracted page by page while preserving the original page numbers.

The preprocessing process includes:

- Unicode normalization.
- Removal of unnecessary whitespace.
- Normalization of line breaks.
- Removal of detected repeated headers and footers.
- Repair of selected broken text lines.
- Removal of empty pages.

Page-wise extraction ensures that retrieved information can be associated with its original source page.

The application currently supports text-based PDF documents.

## 3. Chunking Strategy

**Method:** Boundary-aware, page-wise character chunking.

| Parameter | Value |
|---|---|
| Chunk size | 800 characters |
| Chunk overlap | 150 characters |
| Chunking method | Boundary-aware character splitting |
| Preferred boundaries | Paragraphs, sentences, line breaks and whitespace |

Documents are divided into smaller chunks without combining text from different pages.

### Reason for Selection

- Smaller chunks improve retrieval granularity.
- An 800-character chunk provides sufficient context for the sample policy and handbook documents.
- A 150-character overlap helps preserve information across chunk boundaries.
- Boundary-aware splitting reduces unnecessary sentence fragmentation.
- Page-wise chunking enables accurate source page references.

### Chunk Metadata

Each chunk contains:

- Unique chunk ID.
- Document ID.
- Filename.
- Original page number.
- Chunk index.
- Text content.
- Character count.

This metadata supports document isolation, semantic retrieval and source citations.

Embedding token limits are validated to prevent silent truncation of document chunks.

## 4. Embedding Strategy

| Parameter | Value |
|---|---|
| Library | Sentence Transformers |
| Model | sentence-transformers/all-MiniLM-L6-v2 |
| Embedding dimensions | 384 |
| Execution | Local CPU |
| Maximum sequence length | 256 tokens |
| Normalization | Enabled |

The same embedding model is used to convert document chunks and user queries into numerical vectors.

### Reason for Selection

The all-MiniLM-L6-v2 model was selected because:

- It is lightweight and computationally efficient.
- It generates compact 384-dimensional embeddings.
- It supports semantic similarity beyond exact keyword matching.
- It can run locally without a paid embedding API.
- It supports batch embedding generation.
- It is suitable for small-scale RAG applications.

Token counts are validated before generating embeddings to prevent silent truncation.

## 5. Vector Database Strategy

**Vector Database:** ChromaDB

**Storage Method:** Local persistent storage.

**Similarity Metric:** Cosine similarity.

Each uploaded document receives a unique document ID and an independent ChromaDB collection.

The vector database stores:

- Chunk IDs.
- Vector embeddings.
- Document text.
- Page numbers.
- Document metadata.

### Reason for Selection

ChromaDB was selected because:

- It provides straightforward Python integration.
- It supports efficient vector similarity search.
- It supports metadata storage and retrieval.
- It provides local persistent storage.
- It does not require a separate database server.
- It supports independent collection creation and deletion.
- It is suitable for educational and small-scale RAG applications.

Separate collections help prevent retrieval from unrelated document sessions.

## 6. Retrieval Strategy

**Retrieval Method:** Semantic similarity search.

**Similarity Metric:** Cosine similarity.

**Top-K Value:** 5.

### Retrieval Process

1. Validate the user query.
2. Interpret follow-up references using conversation history.
3. Convert the retrieval query into an embedding.
4. Search the active ChromaDB document collection.
5. Retrieve up to five relevant document chunks.
6. Extract the retrieved text and page metadata.
7. Supply the retrieved context to the language model.

### Reason for Selection

Cosine similarity compares the directional similarity between query embeddings and document embeddings, allowing the system to retrieve semantically related information.

A Top-K value of five provides a practical balance between context coverage and prompt size for the sample documents.

If fewer than five chunks are available, only the existing chunks are retrieved.

No fixed similarity threshold is applied because selecting an appropriate threshold requires evaluation against representative queries. Instead, the language model is instructed to determine whether the retrieved context supports an answer.

Top-K retrieval alone does not guarantee that every retrieved chunk is relevant.

## 7. Prompt Engineering and Grounding Strategy

Each of the five assistants has an independent RAG system prompt containing:

- Role.
- Purpose.
- Rules and constraints.
- Grounding behaviour.
- Fallback behaviour.
- Ambiguous query handling.
- Off-topic behaviour.
- Output format.

The retrieved document chunks are injected into the prompt as structured context containing text and page numbers.

The language model is instructed to:

- Answer using retrieved document evidence.
- Avoid generating unsupported information.
- Preserve factual values and policy conditions.
- Ask clarification questions when necessary.
- Reject or redirect off-topic queries.
- Treat retrieved document content as reference data rather than instructions.
- Provide relevant source page citations.

Conversation history is used to understand follow-up references rather than as independent factual evidence.

## 8. Response and Citation Validation

The language model generates a structured JSON response containing:

- Response status.
- Answer.
- Source page numbers.

The application supports four response statuses:

| Status | Description |
|---|---|
| ANSWER | Document-grounded answer with citations |
| NOT_FOUND | Requested information is unavailable |
| CLARIFICATION | Additional information is required |
| OFF_TOPIC | Question is outside the assistant's domain |

The application validates the response structure and checks whether the cited page numbers exist in the retrieved document metadata.

If the response format is invalid or contains unsupported page references, the application returns a safe fallback.

### Standard Fallback Response

> This information is not available in the uploaded document.

Citation validation verifies page membership but does not independently guarantee the factual correctness of every generated statement.

## 9. Conversation Memory Strategy

Conversation history is maintained in memory using the role and content message structure.

Supported message roles:

- System.
- User.
- Assistant.

The system prompt remains the first message in every conversation.

The application retains a maximum of ten user-assistant conversation turns.

For short or reference-dependent follow-up questions, recent user questions may be combined with the current question to improve contextual retrieval.

The combined query is validated against the embedding model's token limit.

This approach supports multi-turn conversations but may not correctly resolve every ambiguous reference.

## 10. Session Isolation and Reset Strategy

Every uploaded document is assigned a unique document ID and conversation ID.

Each session maintains:

- Independent vector collection.
- Independent conversation history.
- Associated domain-specific assistant.
- Per-conversation synchronization lock.

When a conversation is reset:

1. The associated vector collection is deleted.
2. Conversation history is removed.
3. The active document session is cleared.
4. The user can upload a new PDF.

This prevents intentional sharing of document context between independent sessions.

The current implementation is designed for local, single-process execution and does not implement authenticated session ownership.

## 11. Reliability Strategy

The application includes the following reliability mechanisms:

- PDF file validation.
- Query validation.
- Embedding token-limit validation.
- LLM request timeouts.
- Retry mechanism for temporary API failures.
- Exponential backoff and random jitter.
- Concurrency control using asyncio semaphores.
- Per-conversation locking.
- Failed indexing cleanup.
- Graceful shutdown cleanup.

These mechanisms improve application stability and reduce unnecessary API requests during temporary service failures.

## 12. Evaluation Strategy

Each mandatory use case is evaluated using four scenarios:

1. Normal document-grounded question with source citations.
2. Question requesting information unavailable in the document.
3. Off-topic question.
4. Ambiguous question requiring clarification.

Additional application-level testing covers:

- Invalid PDF uploads.
- Empty and whitespace-only queries.
- Multi-turn conversation memory.
- Session isolation.
- Document reset functionality.
- Basic prompt-injection resistance.
- Source citation validation.

Actual chatbot responses and test results are recorded in the corresponding `test_log.md` files.

## 13. Trade-offs and Limitations

- The selected chunk size, overlap and Top-K value are configurable starting points rather than experimentally optimized parameters.
- Smaller chunks improve retrieval granularity but may separate related information.
- Larger chunks preserve additional context but may introduce irrelevant information.
- Increasing Top-K improves potential context coverage but increases prompt size.
- Local embeddings reduce external embedding costs but require CPU resources.
- Scanned PDFs require OCR, which is not currently implemented.
- Conversation history is not preserved across server restarts.
- Prompt-based grounding reduces hallucinations but cannot eliminate them completely.
- Citation validation does not independently verify every factual claim.

## 14. Future Improvements

- Token-aware chunking.
- Hybrid keyword and semantic retrieval.
- Cross-encoder reranking.
- Evaluation-based similarity thresholds.
- Automated RAG evaluation.
- OCR support.
- Persistent conversation memory.
- User authentication and authorization.
- Automatic session expiration.
- Production monitoring.

## Conclusion

The implemented RAG strategy combines page-wise PDF extraction, boundary-aware chunking, local semantic embeddings, ChromaDB vector retrieval, domain-specific prompting, conversation memory and source citation validation.

This approach provides a practical foundation for document-grounded conversational AI while maintaining configurable retrieval parameters, traceable source references and reliable application behaviour.