# AI Memory Agent Backend

A fully functional FastAPI backend that acts as a memory layer on top of an LLM. It stores chat history, creates embeddings, retrieves relevant memories across chats, reconstructs context, and injects that context into future prompts.

## Core Capabilities
- Store messages in MongoDB
- Store embeddings in Qdrant
- Filter trivial messages before memory storage
- Retrieve relevant past summaries and messages across chats
- Rank memory by similarity, recency, and importance
- Reconstruct usable context
- Build final prompts for continuity
- Generate assistant replies through OpenAI
- Auto-update chat summaries

## Tech Stack
- FastAPI
- MongoDB
- Qdrant
- OpenAI
- Docker Compose

## Project Structure
```text
app/
  api/routes/
  core/
  db/
  models/
  schemas/
  services/
  utils/
tests/
```

## API Endpoints
### `GET /health`
Checks service health.

### `POST /api/v1/chat`
Request:
```json
{
  "user_id": "user-123",
  "chat_id": "chat-abc",
  "message": "I am working on a crop disease detection system using CNNs."
}
```

Response:
```json
{
  "response": "...assistant reply...",
  "used_memories": [],
  "summary_updated": false
}
```

## Local Setup
### 1. Clone and configure
```bash
git clone <your-repo-url>
cd ai_memory_agent_backend
cp .env.example .env
```
Add your `OPENAI_API_KEY` inside `.env`.

### 2. Run with Docker
```bash
docker compose up --build
```

### 3. Open docs
- Swagger UI: `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`

## Non-Docker Setup
```bash
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Make sure MongoDB and Qdrant are already running.

## How the Flow Works
1. User message hits `POST /api/v1/chat`
2. Message is stored in MongoDB
3. Meaningful messages are embedded and stored in Qdrant
4. System retrieves relevant past summaries and messages
5. Retrieved memories are scored and ranked
6. Context is reconstructed
7. Prompt is built and sent to the LLM
8. Assistant response is returned and stored
9. Summary is refreshed when enough messages exist

## Notes
- The summary system is triggered after a minimum message threshold.
- Summaries are prioritized over raw message memory during retrieval.
- Memory excludes the current chat when searching past context.

## Quick Test
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "demo-user",
    "chat_id": "chat-1",
    "message": "I prefer mild food and quick 30-minute dinner recipes."
  }'
```

## Future Extensions
- Redis caching
- LangChain orchestration
- Background summary jobs
- Multi-tenant auth
- Message importance learned from behavior
- Hybrid keyword + vector retrieval
