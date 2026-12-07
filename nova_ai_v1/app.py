import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
app = Flask(__name__)

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/health")
def health():
    return jsonify({"ok": True, "ai_configured": bool(os.getenv("GROQ_API_KEY"))})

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
        if isinstance(item, dict) and item.get("role") in ("user", "assistant") and isinstance(item.get("content"), str):
            safe_messages.append({"role": item["role"], "content": item["content"][:12000]})

    try:
        client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")
        response = client.chat.completions.create(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
            messages=[
                {"role": "system", "content": (
                    "You are NOVA AI, a helpful, honest multilingual assistant. "
                    "Reply in the user's language. You can understand Moroccan Darija, Arabic, "
                    "English, French, and other languages. Be clear and practical. Never claim "
                    "to have performed actions you have not performed."
                )},
                *safe_messages
            ],
            temperature=0.7,
        )
        answer = response.choices[0].message.content or ""
        return jsonify({"reply": answer})
    except Exception:
        app.logger.exception("AI provider request failed")
        return jsonify({"error": "The AI service could not answer right now. Check the server configuration and try again."}), 502

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=False)
