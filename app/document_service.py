from uuid import uuid4

from app.pdf_processor import pdf_processor
from app.text_cleaner import text_cleaner
from app.chunking import document_chunker
from app.embedding_service import embedding_service
from app.vector_store import vector_store
from app.conversation_manager import conversation_manager
import logging

logger = logging.getLogger(__name__)

class DocumentService:

    def index_document(
        self,
        filename: str,
        file_bytes: bytes
    ) -> dict:

        document_id = str(uuid4())

        # Step 1: Extract PDF pages
        raw_pages = pdf_processor.extract_pages(
            filename=filename,
            file_bytes=file_bytes
        )

        # Step 2: Clean extracted text
        cleaned_pages = text_cleaner.clean_pages(
            raw_pages
        )

        if not cleaned_pages:
            raise ValueError(
                "No usable text found in the document."
            )

        # Step 3: Generate chunks
        chunks = document_chunker.chunk_pages(
            pages=cleaned_pages,
            document_id=document_id,
            filename=filename
        )

        if not chunks:
            raise ValueError(
                "No document chunks generated."
            )

        # Step 4: Generate embeddings
        embedded_chunks = embedding_service.embed_chunks(
            chunks
        )

        # Step 5: Store embeddings
        try:

            stored_count = vector_store.store_chunks(
                document_id=document_id,
                embedded_chunks=embedded_chunks
            )

            if stored_count != len(chunks):
                raise RuntimeError(
                    "Document indexing is incomplete."
                )

        except Exception:

            try:

                self.delete_document(document_id)

            except Exception:

                logger.exception(
                    "Partial document cleanup failed."
                )

            raise

        return {
            "document_id": document_id,
            "filename": filename,
            "total_pages": len(cleaned_pages),
            "total_chunks": len(chunks),
            "total_embeddings": stored_count
        }

    def delete_document(
        self,
        document_id: str
    ):

        collection_name = (
            vector_store.get_collection_name(
                document_id
            )
        )

        collections = vector_store.list_collections()

        existing_names = {
            item if isinstance(item, str) else item.name
            for item in collections
        }

        if collection_name in existing_names:

            vector_store.delete_collection(
                document_id
            )


document_service = DocumentService()