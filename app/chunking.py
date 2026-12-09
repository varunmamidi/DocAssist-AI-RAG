import re

from app.config import settings


class DocumentChunker:

    def __init__(
        self,
        chunk_size: int = settings.CHUNK_SIZE,
        chunk_overlap: int = settings.CHUNK_OVERLAP
    ):

        if chunk_size <= 0:
            raise ValueError(
                "Chunk size must be positive."
            )

        if not 0 <= chunk_overlap < chunk_size:
            raise ValueError(
                "Invalid chunk overlap."
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def find_split_position(
        self,
        text: str,
        start: int,
        end: int
    ) -> int:

        if end >= len(text):
            return len(text)

        # Search for a natural boundary near
        # the end of the proposed chunk
        search_start = start + int(
            self.chunk_size * 0.6
        )

        search_start = max(
            search_start,
            start + self.chunk_overlap + 1
        )

        if search_start >= end:
            return end

        segment = text[search_start:end]

        # Boundary preference
        patterns = [
            r"\n\n",
            r"[.!?]\s+",
            r"\n",
            r"\s+"
        ]

        for pattern in patterns:

            matches = list(
                re.finditer(pattern, segment)
            )

            if matches:

                last_match = matches[-1]

                return (
                    search_start
                    + last_match.end()
                )

        # Fall back to fixed-size splitting
        return end

    def split_text(
        self,
        text: str
    ) -> list[str]:

        text = text.strip()

        if not text:
            return []

        chunks = []

        start = 0
        text_length = len(text)

        while start < text_length:

            end = min(
                start + self.chunk_size,
                text_length
            )

            end = self.find_split_position(
                text,
                start,
                end
            )

            chunk = text[start:end].strip()

            if chunk:
                chunks.append(chunk)

            if end >= text_length:
                break

            # Maintain overlap with the next chunk
            next_start = end - self.chunk_overlap

            # Ensure forward progress
            start = max(
                start + 1,
                next_start
            )

        return chunks

    def chunk_pages(
        self,
        pages: list[dict],
        document_id: str,
        filename: str
    ) -> list[dict]:

        all_chunks = []

        for page in pages:

            page_number = page["page"]

            page_chunks = self.split_text(
                page["text"]
            )

            for index, chunk_text in enumerate(
                page_chunks,
                start=1
            ):

                chunk_id = (
                    f"{document_id}"
                    f"_p{page_number}"
                    f"_c{index}"
                )

                all_chunks.append({
                    "chunk_id": chunk_id,
                    "text": chunk_text,
                    "page": page_number,
                    "chunk_index": index,
                    "document_id": document_id,
                    "filename": filename,
                    "character_count": len(chunk_text)
                })

        return all_chunks


document_chunker = DocumentChunker()