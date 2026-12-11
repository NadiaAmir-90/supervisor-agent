#  Supervisor Agent – AI Personal Assistant

An AI-powered personal assistant built with **LangGraph, LangChain, Groq, and FastAPI**. It uses a Supervisor Agent to understand user requests and delegate tasks to specialized agents for calendar scheduling and email management.
The application also integrates Human-in-the-Loop (HITL) approval so users can review an email before it is sent.

##  Features

- **Supervisor Agent:** Understands user requests and coordinates specialized agents.
- **Event Agent:** Handles calendar scheduling requests using natural language.
- **Email Agent:** Generates professional emails based on user instructions.
- **Tool Calling:** Uses tools to perform calendar and email-related actions.
- **Human-in-the-Loop (HITL):** Requests user approval before sending an email.
- **Interactive Chat Interface:** Provides a simple chat-based frontend.
- **FastAPI Backend:** Exposes the agent workflow through REST API endpoints.
- **Groq LLM Integration:** Uses Groq-powered language models for agent reasoning.
- **LangGraph Orchestration:** Manages agent execution and coordination.

## Getting Started

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/NadiaAmir-90/supervisor-agent.git
```

### 2. Navigate to the Project Directory

```bash
cd supervisor-agent
```

### 3. Install uv

If you don't have uv installed:

```bash
pip install uv
```

### 4. Install Dependencies

```bash
uv sync
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory:

```env
GROQ_API_KEY=your_groq_api_key
```
Get your API key from [Groq Console](https://console.groq.com/keys).


### 6. Run the Application

Start the FastAPI development server:

```bash
uv run uvicorn api:app --reload
```
Open the application in your browser:

```text
http://127.0.0.1:8000
```
##  Live Demo

**Render Deployment:** [Open Live Application](YOUR_RENDER_DEPLOY_URL)

##  API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/query` | Sends a user message to the Supervisor Agent and processes the request. |
| POST | `/api/approval` | Submits an approval or rejection decision for a pending email action. |

### Example: Send a User Request

**POST** `/api/query`

```json
{
  "query": "Schedule a meeting with the design team next Tuesday at 2pm and send them an email reminder."
}
```

### Example: Approve or Reject an Email

**POST** `/api/approval`

The exact request body depends on your approval endpoint implementation. It should include the pending action identifier and the user's approval or rejection decision.

##  Future Works

- **Real Calendar Integration:** Integrate Google Calendar API to create, update, and manage actual calendar events.
- **Real Email Integration:** Integrate Gmail API or another email service to send emails.
- **Persistent Memory:** Store conversation history and user preferences across sessions.
- **Database Integration:** Persist events, conversations, and pending approval requests.
- **Advanced Human-in-the-Loop:** Allow users to edit email recipients, subjects, and message bodies before approval.
- **Authentication:** Add user registration and secure login.
- **Streaming Responses:** Display agent responses and execution progress in real time.
- **Improved Error Handling:** Add robust validation, retries, and API error handling.

---