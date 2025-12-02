document.addEventListener("DOMContentLoaded", () => {
    const sendBtn = document.querySelector("button");
    const textarea = document.querySelector("#textAreaExample3");
    const chatContainer = document.querySelector("#chat-box");
    const addMessage = (sender, message) => {
    const alignment = sender === "user" ? "justify-content-end text-end" : "justify-content-start text-start";
    const senderClass = sender === "user" ? "user" : "bot"; 
    chatContainer.insertAdjacentHTML(
        "beforeend",
        `<li class="d-flex ${alignment} mb-4 ${senderClass}">
            <div class="card mask-custom w-75">
                <div class="card-body">
                    <p class="mb-0">${message}</p>
                </div>
            </div>
        </li>`
    );
    chatContainer.scrollTop = chatContainer.scrollHeight;
};


    sendBtn.addEventListener("click", async () => {
        const message = textarea.value.trim();
        if (!message) return;

        addMessage("user", message);
        textarea.value = "";

        try {
            const res = await fetch("/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ message })
            });

            const data = await res.json();
            addMessage("bot", data.response);
        } catch (err) {
            addMessage("bot", "Erreur lors de l'envoi du message : " + err.message);
        }
    });

    textarea.addEventListener("keypress", async (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            sendBtn.click();
        }
    });
});
