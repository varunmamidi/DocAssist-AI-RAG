import asyncio
import logging

from pathlib import Path
from contextlib import asynccontextmanager
from app.vector_store import vector_store

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    HTTPException
)

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import BASE_DIR, settings
from app.schemas import (
    UploadResponse,
    BotResponse,
    ChatRequest,
    ChatResponse,
    ResetRequest,
    ResetResponse
)
from app.prompt_manager import prompt_manager
from app.document_service import document_service
from app.conversation_manager import (
    conversation_manager,
    SessionLimitError
)
from app.embedding_service import embedding_service
from app.pdf_processor import PDFValidationError
from app.llm_service import llm_service

from app.rag_service import (
    rag_service,
    ConversationExpiredError,
    DocumentUnavailableError
)

from groq import (
    RateLimitError,
    APITimeoutError,
    APIConnectionError,
    APIStatusError
)

logger = logging.getLogger(__name__)
upload_semaphore = asyncio.Semaphore(
    settings.MAX_CONCURRENT_UPLOADS
)

@asynccontextmanager
async def lifespan(app: FastAPI):

    await asyncio.to_thread(
        embedding_service.load_model
    )

    try:

        yield

    finally:

        logger.info(
            "Cleaning up active document sessions."
        )

        active_sessions = list(
            conversation_manager.conversations.items()
        )

        for conversation_id, conversation in active_sessions:

            try:

                async with conversation.lock:

                    await asyncio.to_thread(
                        document_service.delete_document,
                        conversation.document_id
                    )

                    conversation_manager.delete_conversation(
                        conversation_id
                    )

            except Exception:

                logger.exception(
                    "Session cleanup failed."
                )

        await llm_service.client.close()

app = FastAPI(
    title="Multi-Domain RAG Chatbot",
    description=(
        "Document-based AI chatbot using FastAPI, "
        "ChromaDB, Sentence Transformers and Groq."
    ),
    version="1.0.0",
    lifespan=lifespan
)

app.mount(
    "/static",
    StaticFiles(
        directory=str(BASE_DIR / "static")
    ),
    name="static"
)

@app.get("/")
async def home():

    return FileResponse(
        BASE_DIR / "templates" / "index.html"
    )

@app.get("/health")
async def health():

    return {
        "status": "healthy"
    }

@app.get(
    "/bots",
    response_model=list[BotResponse]
)
async def get_bots():

    return prompt_manager.get_bots()

@app.post(
    "/upload",
    response_model=UploadResponse,
    status_code=201
)
async def upload_document(
    bot_id: str = Form(...),
    file: UploadFile = File(...)
):

    document_id = None

    try:

        # Validate selected chatbot
        if not prompt_manager.is_valid_bot(bot_id):

            raise HTTPException(
                status_code=400,
                detail="Invalid chatbot selected."
            )

        filename = Path(
            file.filename or ""
        ).name

        # Validate file extension
        if Path(filename).suffix.lower() != ".pdf":

            raise HTTPException(
                status_code=400,
                detail="Only PDF files are supported."
            )

        # Read only up to the configured limit
        max_size = (
            settings.MAX_PDF_SIZE_MB
            * 1024
            * 1024
        )

        file_bytes = await file.read(
            max_size + 1
        )

        if len(file_bytes) > max_size:

            raise HTTPException(
                status_code=413,
                detail=(
                    f"PDF size must not exceed "
                    f"{settings.MAX_PDF_SIZE_MB} MB."
                )
            )

        # Execute document indexing
        async with upload_semaphore:

            result = await asyncio.to_thread(
                document_service.index_document,
                filename,
                file_bytes
            )

        document_id = result["document_id"]

        # Create document-specific conversation
        conversation_id = (
            conversation_manager.create_conversation(
                bot_id=bot_id,
                document_id=document_id
            )
        )

        return {
            "message": "Document indexed successfully.",
            "bot_id": bot_id,
            "conversation_id": conversation_id,
            **result
        }
    except SessionLimitError as exc:

        if document_id:

            try:

                await asyncio.to_thread(
                    document_service.delete_document,
                    document_id
                )

            except Exception:

                logger.exception(
                    "Document cleanup failed."
                )

        raise HTTPException(
            status_code=503,
            detail=str(exc)
        ) from exc
    except HTTPException:

        raise

    except PDFValidationError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except Exception as exc:

        if document_id:

            try:

                await asyncio.to_thread(
                    document_service.delete_document,
                    document_id
                )

            except Exception:

                logger.exception(
                    "Document cleanup failed."
                )

        logger.exception(
            "Document indexing failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Document indexing failed."
        ) from exc

    finally:

        await file.close()



@app.post(
    "/chat",
    response_model=ChatResponse
)
async def chat(request: ChatRequest):

    # Step 1: Retrieve conversation
    try:

        conversation = (
            conversation_manager.get_conversation(
                request.conversation_id
            )
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=404,
            detail=(
                "Conversation not found. "
                "Please upload a PDF first."
            )
        ) from exc

    try:

        # Step 2: Verify indexed document
        
        # Step 3: Generate RAG answer
        result = await rag_service.generate_answer(
            bot_id=conversation.bot_id,
            document_id=conversation.document_id,
            query=request.message,
            conversation_id=request.conversation_id
        )

        # Step 4: Return validated response
        return {
            "conversation_id": result["conversation_id"],
            "status": result["status"],
            "answer": result["answer"],
            "sources": result["sources"],
            "model": result["model"]
        }
    except ConversationExpiredError as exc:

            raise HTTPException(
                status_code=404,
                detail="Conversation expired. Upload a PDF again."
            ) from exc

    except DocumentUnavailableError as exc:

            raise HTTPException(
                status_code=409,
                detail="Indexed document unavailable. Upload a PDF again."
            ) from exc

    except TimeoutError as exc:

            raise HTTPException(
                status_code=504,
                detail="AI processing exceeded the allowed time."
            ) from exc

    except HTTPException:

        raise

    except RateLimitError as exc:

        raise HTTPException(
            status_code=429,
            detail=(
                "AI service rate limit exceeded. "
                "Please try again later."
            )
        ) from exc

    except APITimeoutError as exc:

        raise HTTPException(
            status_code=504,
            detail="AI service request timed out."
        ) from exc

    except APIConnectionError as exc:

        raise HTTPException(
            status_code=503,
            detail="Unable to connect to the AI service."
        ) from exc

    except APIStatusError as exc:

        logger.warning(
            "Groq API returned status %s",
            exc.status_code
        )

        raise HTTPException(
            status_code=502,
            detail="AI service failed to generate a response."
        ) from exc

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except Exception as exc:

        logger.exception("Chat request failed.")

        raise HTTPException(
            status_code=500,
            detail="Unable to process the chat request."
        ) from exc


@app.post(
    "/chat/reset",
    response_model=ResetResponse
)
async def reset_chat(request: ResetRequest):

    try:

        conversation = (
            conversation_manager.get_conversation(
                request.conversation_id
            )
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        ) from exc

    try:

        async with conversation.lock:
            if not conversation_manager.is_active(
                request.conversation_id,
                conversation
            ):

                raise HTTPException(
                    status_code=404,
                    detail="Conversation already reset."
                )

            # Step 1: Delete document vector collection
            await asyncio.to_thread(
                document_service.delete_document,
                conversation.document_id
            )

            # Step 2: Delete conversation memory
            conversation_manager.delete_conversation(
                request.conversation_id
            )

        # Step 3: Return success response
        return {
            "message": (
                "Conversation and document "
                "reset successfully."
            ),
            "conversation_id": request.conversation_id
        }
    except HTTPException:
        raise

    except Exception as exc:

        logger.exception("Chat reset failed.")

        raise HTTPException(
            status_code=500,
            detail="Unable to reset the conversation."
        ) from exc