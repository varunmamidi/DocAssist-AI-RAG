const botList = document.getElementById("botList");
const pdfFile = document.getElementById("pdfFile");
const uploadBtn = document.getElementById("uploadBtn");
const uploadStatus = document.getElementById("uploadStatus");

const documentInfo = document.getElementById("documentInfo");
const documentName = document.getElementById("documentName");
const documentPages = document.getElementById("documentPages");
const documentChunks = document.getElementById("documentChunks");

const botTitle = document.getElementById("botTitle");
const chatSubtitle = document.getElementById("chatSubtitle");
const connectionStatus = document.getElementById("connectionStatus");

const chatMessages = document.getElementById("chatMessages");
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const resetBtn = document.getElementById("resetBtn");

const loadingIndicator = document.getElementById("loadingIndicator");
const loadingText = document.getElementById("loadingText");

/* Application state */

let selectedBot = null;
let conversationId = null;
let documentId = null;
let busy = false;

const MAX_PDF_SIZE = 10 * 1024 * 1024;

/* Common API function */

async function apiRequest(url, options = {}) {

    const response = await fetch(url, options);

    let data;

    try {
        data = await response.json();
    } catch {
        throw new Error("Invalid server response.");
    }

    if (!response.ok) {

        let message = "Request failed.";

        if (typeof data.detail === "string") {
            message = data.detail;
        } else if (Array.isArray(data.detail)) {
            message = data.detail
                .map(error => error.msg)
                .join(", ");
        }

        const error = new Error(message);
        error.status = response.status;

        throw error;
    }

    return data;
}

/* Loading and control management */

function updateControls() {

    uploadBtn.disabled = busy || !selectedBot;

    pdfFile.disabled = busy;

    messageInput.disabled = busy || !conversationId;

    sendBtn.disabled = busy || !conversationId;

    resetBtn.disabled = busy || !conversationId;

    document.querySelectorAll(".bot-button")
        .forEach(button => {
            button.disabled = busy;
        });
}

function setLoading(isLoading, text = "") {

    busy = isLoading;

    loadingText.textContent = text;

    loadingIndicator.classList.toggle(
        "hidden",
        !isLoading
    );

    updateControls();
}

function setUploadStatus(message, type = "") {

    uploadStatus.textContent = message;

    uploadStatus.className = "upload-status";

    if (type) {
        uploadStatus.classList.add(type);
    }
}

/* Load available assistants */

async function loadBots() {

    try {

        const bots = await apiRequest("/bots");

        botList.replaceChildren();

        bots.forEach(bot => {

            const button = document.createElement("button");

            button.className = "bot-button";

            button.textContent = bot.name;

            button.dataset.botId = bot.bot_id;

            button.addEventListener("click", () => {
                selectBot(bot);
            });

            botList.appendChild(button);
        });

        if (bots.length > 0) {
            await selectBot(bots[0]);
        }

    } catch (error) {

        botList.textContent =
            "Unable to load assistants.";

        setUploadStatus(error.message, "error");
    }

    updateControls();
}

/* Select assistant */

async function selectBot(bot) {

    if (busy) return;

    if (selectedBot?.bot_id === bot.bot_id) {
        return;
    }

    if (conversationId) {

        const confirmed = confirm(
            "Changing the assistant will clear the current " +
            "conversation and uploaded document. Continue?"
        );

        if (!confirmed) return;

        const success = await resetConversation(false);

        if (!success) return;
    }

    selectedBot = bot;

    document.querySelectorAll(".bot-button")
        .forEach(button => {

            button.classList.toggle(
                "active",
                button.dataset.botId === bot.bot_id
            );
        });

    botTitle.textContent = bot.name;

    chatSubtitle.textContent =
        "Upload a PDF to start chatting.";

    showWelcome();

    updateControls();
}

/* Welcome message */

function showWelcome() {

    chatMessages.replaceChildren();

    const welcome = document.createElement("div");

    welcome.className = "welcome-message";

    const heading = document.createElement("h2");

    heading.textContent = selectedBot
        ? selectedBot.name
        : "Welcome to DocAssist AI";

    const description = document.createElement("p");

    description.textContent =
        "Upload a relevant PDF and ask questions " +
        "about its contents.";

    welcome.append(heading, description);

    chatMessages.appendChild(welcome);
}

/* Upload PDF */

async function uploadDocument() {

    if (busy) return;

    if (!selectedBot) {

        setUploadStatus(
            "Please select an assistant.",
            "error"
        );

        return;
    }

    const file = pdfFile.files[0];

    if (!file) {

        setUploadStatus(
            "Please select a PDF file.",
            "error"
        );

        return;
    }

    if (!file.name.toLowerCase().endsWith(".pdf")) {

        setUploadStatus(
            "Only PDF files are supported.",
            "error"
        );

        return;
    }

    if (file.size === 0) {

        setUploadStatus(
            "The selected PDF is empty.",
            "error"
        );

        return;
    }

    if (file.size > MAX_PDF_SIZE) {

        setUploadStatus(
            "PDF size must not exceed 10 MB.",
            "error"
        );

        return;
    }

    // Clear the previous document before replacing it.

    if (conversationId) {

        const confirmed = confirm(
            "Replace the current document and clear its chat?"
        );

        if (!confirmed) return;

        const success = await resetConversation(false);

        if (!success) return;
    }

    const formData = new FormData();

    formData.append("bot_id", selectedBot.bot_id);

    formData.append("file", file);

    setLoading(true, "Processing and indexing PDF...");

    setUploadStatus("Indexing document...");

    try {

        const data = await apiRequest("/upload", {

            method: "POST",

            body: formData
        });

        conversationId = data.conversation_id;

        documentId = data.document_id;

        documentName.textContent = data.filename;

        documentPages.textContent =
            `Indexed pages: ${data.total_pages}`;

        documentChunks.textContent =
            `Document chunks: ${data.total_chunks}`;

        documentInfo.classList.remove("hidden");

        setUploadStatus(
            "Document indexed successfully.",
            "success"
        );

        connectionStatus.textContent = "Document ready";

        connectionStatus.classList.add("ready");

        chatSubtitle.textContent =
            `Chatting with ${data.filename}`;

        chatMessages.replaceChildren();

        addMessage(
            "assistant",
            "Your document has been indexed successfully. " +
            "You can now ask questions about its contents."
        );

        pdfFile.value = "";

    } catch (error) {

        setUploadStatus(error.message, "error");

    } finally {

        setLoading(false);

        if (conversationId) {
            messageInput.focus();
        }
    }
}

/* Display messages */

function addMessage(role, content, sources = []) {

    const welcome = chatMessages.querySelector(
        ".welcome-message"
    );

    if (welcome) {
        welcome.remove();
    }

    const message = document.createElement("div");

    message.className = `message ${role}`;

    const label = document.createElement("div");

    label.className = "message-label";

    label.textContent =
        role === "user"
            ? "You"
            : role === "error"
                ? "Error"
                : selectedBot?.name || "Assistant";

    const body = document.createElement("div");

    body.className = "message-content";

    body.textContent = content;

    message.append(label, body);

    if (sources.length > 0) {

        const sourceElement = document.createElement("div");

        sourceElement.className = "sources";

        sourceElement.textContent =
            sources.length === 1
                ? `Source: Page ${sources[0]}`
                : `Sources: Pages ${sources.join(", ")}`;

        message.appendChild(sourceElement);
    }

    chatMessages.appendChild(message);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}

/* Send user message */

async function sendMessage(event) {

    event.preventDefault();

    if (busy || !conversationId) return;

    const message = messageInput.value.trim();

    if (!message) return;

    addMessage("user", message);

    messageInput.value = "";

    setLoading(true, "Retrieving context and generating answer...");

    try {

        const data = await apiRequest("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                conversation_id: conversationId,
                message: message
            })
        });

        addMessage(
            "assistant",
            data.answer,
            data.sources || []
        );

    } catch (error) {

        if (error.status === 404 || error.status === 409) {

            if (error.status === 409) {

                try {

                    await apiRequest("/chat/reset", {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            conversation_id: conversationId
                        })
                    });

                } catch (resetError) {

                    if (resetError.status !== 404) {

                        addMessage("error", resetError.message);

                        return;
                    }
                }
            }

            clearDocumentState();

            addMessage(
                "error",
                "Your document session is no longer available. " +
                "Please upload the PDF again."
            );

} else {

            addMessage("error", error.message);

            // Allow the user to retry the failed question.
            messageInput.value = message;
        }

    } finally {

        setLoading(false);

        if (conversationId) {
            messageInput.focus();
        }
    }
}

/* Clear frontend document state */

function clearDocumentState() {

    conversationId = null;

    documentId = null;

    pdfFile.value = "";

    messageInput.value = "";

    documentInfo.classList.add("hidden");

    documentName.textContent = "";

    documentPages.textContent = "";

    documentChunks.textContent = "";

    connectionStatus.textContent = "No document";

    connectionStatus.classList.remove("ready");

    chatSubtitle.textContent =
        "Upload a PDF to start chatting.";

    setUploadStatus("No document uploaded");

    showWelcome();

    updateControls();
}

/* Reset backend and frontend */

async function resetConversation(askConfirmation = true) {

    if (busy) return false;

    if (!conversationId) {

        clearDocumentState();

        return true;
    }

    if (askConfirmation) {

        const confirmed = confirm(
            "Reset conversation and remove the indexed document?"
        );

        if (!confirmed) return false;
    }

    setLoading(true, "Resetting conversation...");

    try {

        await apiRequest("/chat/reset", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                conversation_id: conversationId
            })
        });

        clearDocumentState();

        return true;

    } catch (error) {

        if (error.status === 404) {

            clearDocumentState();

            return true;
        }

        addMessage("error", error.message);

        return false;

    } finally {

        setLoading(false);
    }
}

/* Event listeners */

uploadBtn.addEventListener(
    "click",
    uploadDocument
);

chatForm.addEventListener(
    "submit",
    sendMessage
);

resetBtn.addEventListener("click", () => {

    resetConversation(true);
});

/* Enter to send, Shift + Enter for new line */

messageInput.addEventListener("keydown", event => {

    if (
        event.key === "Enter" &&
        !event.shiftKey &&
        !event.isComposing
    ) {

        event.preventDefault();

        if (!busy && conversationId) {
            chatForm.requestSubmit();
        }
    }
});

/* Initialize application */

updateControls();

loadBots();