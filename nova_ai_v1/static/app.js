
const chat = document.getElementById("chat");
const form = document.getElementById("chatForm");
const input = document.getElementById("messageInput");
const sendButton = document.getElementById("sendButton");
const imageInput = document.getElementById("imageInput");
const imagePreview = document.getElementById("imagePreview");
const previewImage = document.getElementById("previewImage");
const removeImage = document.getElementById("removeImage");

let selectedImage = null;
let messages = [];

function addMessage(role, content, image = null) {
    const bubble = document.createElement("div");
    bubble.className = `message ${role}`;

    if (image) {
        const img = document.createElement("img");
        img.src = image;
        img.alt = "Uploaded image";
        img.className = "chat-image";
        bubble.appendChild(img);
    }

    const text = document.createElement("p");
    text.textContent = content;
    bubble.appendChild(text);

    chat.appendChild(bubble);
    chat.scrollTop = chat.scrollHeight;
    return bubble;
}

function showPreview(file) {
    if (!file) return;

    const allowed = ["image/jpeg", "image/png", "image/webp"];

    if (!allowed.includes(file.type)) {
        alert("Please select a JPG, PNG, or WEBP image.");
        imageInput.value = "";
        return;
    }

    if (file.size > 5 * 1024 * 1024) {
        alert("Image must be smaller than 5 MB.");
        imageInput.value = "";
        return;
    }

    const reader = new FileReader();

    reader.onload = () => {
        selectedImage = reader.result;
        previewImage.src = selectedImage;
        imagePreview.hidden = false;
    };

    reader.readAsDataURL(file);
}

imageInput.addEventListener("change", () => {
    showPreview(imageInput.files[0]);
});

removeImage.addEventListener("click", () => {
    selectedImage = null;
    imageInput.value = "";
    previewImage.src = "";
    imagePreview.hidden = true;
});

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const message = input.value.trim();

    if (!message && !selectedImage) return;

    const userMessage = message || "Please describe this image.";
    addMessage("user", userMessage, selectedImage);

    const payload = {
        role: "user",
        content: userMessage
    };

    if (selectedImage) {
        payload.image = selectedImage;
    }

    messages.push(payload);

    input.value = "";
    input.disabled = true;
    sendButton.disabled = true;
    sendButton.textContent = "Thinking...";

    selectedImage = null;
    imageInput.value = "";
    previewImage.src = "";
    imagePreview.hidden = true;

    const loading = addMessage("assistant", "NOVA is thinking...");

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ messages })
        });

        const data = await response.json();

        loading.remove();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong.");
        }

        const reply = data.reply || "I couldn't generate a response.";
        addMessage("assistant", reply);

        messages.push({
            role: "assistant",
            content: reply
        });

        messages = messages.slice(-20);

    } catch (error) {
        loading.remove();
        addMessage("assistant", "Error: " + error.message);
    } finally {
        input.disabled = false;
        sendButton.disabled = false;
        sendButton.textContent = "Send";
        input.focus();
    }
});
