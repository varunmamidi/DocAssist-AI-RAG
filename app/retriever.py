from app.config import settings
from app.embedding_service import embedding_service
from app.vector_store import vector_store


class DocumentRetriever:

    def __init__(self):
        self.top_k = settings.TOP_K

    def retrieve(self,document_id: str,query: str,top_k: int | None = None) -> list[dict]:

        query = query.strip()

        if not query:
            raise ValueError(
                "Query cannot be empty."
            )

        if not document_id.strip():
            raise ValueError(
                "Document ID cannot be empty."
            )

        k = self.top_k if top_k is None else top_k

        if k <= 0:
            raise ValueError(
                "Top-k must be positive."
            )

        # Step 1: Generate query embedding
        query_embedding = (
            embedding_service.generate_query_embedding(
                query
            )
        )

        # Step 2: Search vector database
        retrieved_chunks = (
            vector_store.similarity_search(
                document_id=document_id,
                query_embedding=query_embedding,
                top_k=k
            )
        )

        # Step 3: Return relevant chunks
        return retrieved_chunks


document_retriever = DocumentRetriever()