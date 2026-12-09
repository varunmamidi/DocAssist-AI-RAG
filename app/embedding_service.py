from sentence_transformers import SentenceTransformer

from app.config import settings


class EmbeddingService:

    def __init__(self):

        self.model_name = settings.EMBEDDING_MODEL

        self.model = None

    def load_model(self):

        if self.model is None:

            print("Loading embedding model...")

            self.model = SentenceTransformer(
                self.model_name,
                device="cpu"
            )

            print("Embedding model loaded.")

        return self.model

    def get_embedding_dimension(self) -> int:

        model = self.load_model()

        return model.get_sentence_embedding_dimension()

    def get_token_count(self, text: str) -> int:

        model = self.load_model()

        tokens = model.tokenizer(
            text,
            add_special_tokens=True,
            truncation=False
        )

        return len(tokens["input_ids"])

    def validate_token_limit(self, text: str):

        model = self.load_model()

        token_count = self.get_token_count(text)

        if token_count > model.max_seq_length:

            raise ValueError(
                f"Text contains {token_count} tokens, "
                f"but the embedding model supports "
                f"{model.max_seq_length} tokens."
            )

    def generate_embeddings(
        self,
        texts: list[str]
    ) -> list[list[float]]:

        if not texts:
            return []

        for text in texts:

            if not text.strip():

                raise ValueError(
                    "Cannot embed empty text."
                )

            self.validate_token_limit(text)

        model = self.load_model()

        embeddings = model.encode(
            texts,
            batch_size=32,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False
        )

        return embeddings.tolist()

    def generate_query_embedding(
        self,
        query: str
    ) -> list[float]:

        if not query.strip():

            raise ValueError(
                "Query cannot be empty."
            )

        return self.generate_embeddings(
            [query]
        )[0]

    def embed_chunks(
        self,
        chunks: list[dict]
    ) -> list[dict]:

        if not chunks:
            return []

        texts = [
            chunk["text"]
            for chunk in chunks
        ]

        embeddings = self.generate_embeddings(
            texts
        )

        embedded_chunks = []

        for chunk, embedding in zip(
            chunks,
            embeddings
        ):

            embedded_chunks.append({
                **chunk,
                "embedding": embedding
            })

        return embedded_chunks


embedding_service = EmbeddingService()