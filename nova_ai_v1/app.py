
import os
import base64
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
app = Flask(__name__)

MAX_IMAGE_SIZE = 5 * 1024 * 1024

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/health")
@app.get("/healthz")
def health():
    return jsonify({
        "ok": True,
        "ai_configured": bool(os.getenv("GROQ_API_KEY"))
    })

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    messages = data.get("messages", [])

    if not isinstance(messages, list) or not messages:
        return jsonify({"error": "Please send a message."}), 400

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return jsonify({
            "error": "NOVA is not connected yet. Add GROQ_API_KEY to the server environment."
        }), 503

    safe_messages = []

    for item in messages[-20:]:
        if not isinstance(item, dict):
            continue

        role = item.get("role")
        content = item.get("content")

        if role not in ("user", "assistant"):
            continue

        if isinstance(content, str):
            safe_messages.append({
                "role": role,
                "content": content[:12000]
            })
            continue

        if role == "user" and isinstance(item.get("image"), str):
            image = item["image"]

            if not image.startswith("data:image/"):
                return jsonify({"error": "Invalid image format."}), 400

            try:
                header, encoded = image.split(",", 1)
                mime = header.split(";")[0].replace("data:", "")

                if mime not in ("image/jpeg", "image/png", "image/webp"):
                    return jsonify({"error": "Use JPG, PNG, or WEBP images."}), 400

                image_bytes = base64.b64decode(encoded, validate=True)

                if len(image_bytes) > MAX_IMAGE_SIZE:
                    return jsonify({"error": "Image must be smaller than 5 MB."}), 400

            except Exception:
                return jsonify({"error": "Invalid image data."}), 400

            safe_messages.append({
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": str(content or "Describe this image.")[:12000]
                    },
                    {
                        "type": "image_url",
                        "image_url": {"url": image}
                    }
                ]
            })

    try:
        client = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )

        system_message = {
            "role": "system",
            "content": (
                "You are NOVA AI, a helpful, honest multilingual assistant. "
                "Reply in the user's language. Understand Moroccan Darija, Arabic, "
                "English, French, and other languages. Be clear and practical. "
                "When the user sends an image, analyze only what is visible. "
                "Never claim to have performed actions you have not performed."
            )
        }

        has_image = any(
            isinstance(item, dict) and isinstance(item.get("image"), str)
            for item in messages
        )

        model = os.getenv(
            "GROQ_VISION_MODEL" if has_image else "GROQ_MODEL",
            "qwen/qwen3.8-27b" if has_image else "openai/gpt-oss-20b"
        )

        response = client.chat.completions.create(
            model=model,
            messages=[system_message] + safe_messages,
            temperature=0.7,
        )

        answer = response.choices[0].message.content or ""
        return jsonify({"reply": answer})

    except Exception:
        app.logger.exception("AI provider request failed")
        return jsonify({
            "error": "The AI service could not answer right now. Check the server configuration and try again."
        }), 502


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=False
    )
