import hashlib

import chromadb

from app.config import settings


class VectorStore:

    def __init__(self):

        self.client = chromadb.PersistentClient(
            path=str(settings.CHROMA_DB_PATH)
        )

    def get_collection_name(
        self,
        document_id: str
    ) -> str:

        hashed_id = hashlib.sha256(
            document_id.encode("utf-8")
        ).hexdigest()[:32]

        return f"doc_{hashed_id}"

    def create_collection(
        self,
        document_id: str
    ):

        collection_name = self.get_collection_name(
            document_id
        )

        collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=None,
            metadata={
                "hnsw:space": "cosine"
            }
        )

        return collection

    def get_collection(
        self,
        document_id: str
    ):

        collection_name = self.get_collection_name(
            document_id
        )

        return self.client.get_collection(
            name=collection_name,
            embedding_function=None
        )

    def store_chunks(
        self,
        document_id: str,
        embedded_chunks: list[dict]
    ) -> int:

        if not embedded_chunks:

            raise ValueError(
                "No embedded chunks to store."
            )

        if any(
            chunk["document_id"] != document_id
            for chunk in embedded_chunks
        ):

            raise ValueError(
                "Document ID mismatch."
            )

        collection = self.create_collection(
            document_id
        )

        ids = []
        documents = []
        embeddings = []
        metadatas = []

        for chunk in embedded_chunks:

            ids.append(
                chunk["chunk_id"]
            )

            documents.append(
                chunk["text"]
            )

            embeddings.append(
                chunk["embedding"]
            )

            metadatas.append({
                "page": chunk["page"],
                "chunk_index": chunk["chunk_index"],
                "document_id": chunk["document_id"],
                "filename": chunk["filename"],
                "character_count": chunk["character_count"]
            })

        collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        return collection.count()

    def get_document_count(
        self,
        document_id: str
    ) -> int:

        collection = self.get_collection(
            document_id
        )

        return collection.count()

    def get_stored_chunks(
        self,
        document_id: str,
        limit: int = 5
    ):

        collection = self.get_collection(
            document_id
        )

        return collection.get(
            limit=limit,
            include=[
                "documents",
                "metadatas",
                "embeddings"
            ]
        )

    def list_collections(self):

        return self.client.list_collections()

    def delete_collection(
        self,
        document_id: str
    ):

        collection_name = self.get_collection_name(
            document_id
        )

        self.client.delete_collection(
            name=collection_name
        )
    def similarity_search(
        self,
        document_id: str,
        query_embedding: list[float],
        top_k: int
    ) -> list[dict]:

        if top_k <= 0:
            raise ValueError(
                "Top-k must be positive."
            )

        collection = self.get_collection(
            document_id
        )

        total_chunks = collection.count()

        if total_chunks == 0:
            return []

        n_results = min(
            top_k,
            total_chunks
        )

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        retrieved_chunks = []

        for index, chunk_id in enumerate(
            results["ids"][0]
        ):

            metadata = results["metadatas"][0][index]

            distance = float(
                results["distances"][0][index]
            )

            retrieved_chunks.append({
                **metadata,
                "chunk_id": chunk_id,
                "text": results["documents"][0][index],
                "distance": distance,
                "similarity_score": 1 - distance
            })

        return retrieved_chunks


vector_store = VectorStore()