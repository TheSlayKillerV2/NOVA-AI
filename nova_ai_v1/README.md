# NOVA AI — Version 1.1

A responsive multilingual AI chat web app built with Flask and a Groq-hosted model through Groq's OpenAI-compatible API.

## Important
This is application source code, not a hosted public website. It needs a server and a Groq API key to generate real AI answers. The key must stay in server-side environment variables (never in browser JavaScript or a public GitHub repository).

## Run locally
1. Install Python 3.10+.
2. Open a terminal in this folder.
3. Create and activate a virtual environment:
   - Windows: `python -m venv .venv` then `.venv\\Scripts\\activate`
   - macOS/Linux: `python -m venv .venv` then `source .venv/bin/activate`
4. Install packages: `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and add your Groq API key.
6. Run: `python app.py`
7. Open `http://127.0.0.1:5000`

## Deploy on Render free instance
1. Push this project to a GitHub repository.
2. In Render, create a new **Web Service** connected to that repository.
3. Select the **Free** instance.
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn app:app`
6. Add environment variables in Render:
   - `GROQ_API_KEY` = your private Groq key
   - `GROQ_MODEL` = `openai/gpt-oss-20b`
7. Deploy. The free instance may sleep after inactivity and has usage limits.

## AI provider
Groq's API supports the OpenAI Python client when configured with `base_url="https://api.groq.com/openai/v1"`. Free API usage is limited by the account's model-specific rate limits; check your Groq console before launch. Never share your API key in chat or commit it to GitHub.

## Current features
- Responsive desktop/mobile layout
- Chat interface and suggested prompts
- Server-side AI API call
- Basic error handling and health endpoint
- Conversation history in the current browser session only

## Not included yet
User accounts, database, saved chats, payments, ad network integration, analytics, custom domain and production security review.
