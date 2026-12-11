
const chat = document.getElementById("chat");
const form = document.getElementById("chat-form");
const input = document.getElementById("message-input");
const sendButton = document.getElementById("send-button");
const approvalArea = document.getElementById("approval-area");

const threadId = crypto.randomUUID();

function addMessage(text, sender) {
    const message = document.createElement("div");
    message.className = `message ${sender}`;
    message.textContent = text;
    chat.appendChild(message);
    chat.scrollTop = chat.scrollHeight;
}

function setLoading(loading) {
    sendButton.disabled = loading;
    input.disabled = loading;
    sendButton.textContent = loading ? "Working..." : "Send";
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const message = input.value.trim();
    if (!message) return;

    addMessage(message, "user");
    input.value = "";

    setLoading(true);

    try {
        const response = await fetch("/api/query", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                thread_id: threadId,
                message: message
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Request failed");
        }

        handleAgentResponse(data);

    } catch (error) {
        addMessage(`Error: ${error.message}`, "assistant");
    } finally {
        setLoading(false);
    }
});

function handleAgentResponse(data) {
    if (data.status === "completed") {
        addMessage(data.response, "assistant");
        return;
    }

    if (data.status === "approval_required") {
        showApproval(data.approval);
    }
}

function showApproval(actions) {
    approvalArea.innerHTML = "";

    actions.forEach((action) => {
        const card = document.createElement("div");
        card.className = "approval-card";

        const heading = document.createElement("h3");
        heading.textContent = "Email approval required";

        const details = document.createElement("pre");
        details.textContent = JSON.stringify(action.args, null, 2);

        const buttons = document.createElement("div");
        buttons.className = "approval-actions";

        const approveButton = document.createElement("button");
        approveButton.textContent = "Approve";

        const rejectButton = document.createElement("button");
        rejectButton.textContent = "Reject";
        rejectButton.className = "reject";

        approveButton.onclick = () => submitApproval("approve");
        rejectButton.onclick = () => submitApproval("reject");

        buttons.append(approveButton, rejectButton);
        card.append(heading, details, buttons);
        approvalArea.appendChild(card);
    });
}

async function submitApproval(decision) {
    const buttons = approvalArea.querySelectorAll("button");
    buttons.forEach(button => button.disabled = true);

    try {
        const response = await fetch("/api/approval", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                thread_id: threadId,
                decision: decision
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Approval failed");
        }

        approvalArea.innerHTML = "";

        if (data.status === "completed") {
            addMessage(data.response, "assistant");
        } else {
            handleAgentResponse(data);
        }

    } catch (error) {
        buttons.forEach(button => button.disabled = false);
        addMessage(`Error: ${error.message}`, "assistant");
    }
}
