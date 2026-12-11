from dotenv import load_dotenv
load_dotenv()
import json
from langchain.chat_models import init_chat_model
from langchain.tools import tool, ToolRuntime
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from subagent import event_agent, email_agent

llm = init_chat_model("groq:openai/gpt-oss-120b")

APPROVAL_PREFIX = "__EMAIL_APPROVAL__:"

@tool
def event_manager(query: str) -> str:
    """Schedule calendar events using natural language."""

    result = event_agent.invoke({
        "messages": [
            {"role": "user", "content": query}
        ]
    })

    return result["messages"][-1].content

@tool
def email_manager(query: str, runtime: ToolRuntime) -> str:
    """Prepare and send emails using natural language.

    Use this for email notifications and reminders.
    Email sending requires human approval.
    """

    outer_thread_id = runtime.config["configurable"]["thread_id"]
    email_thread_id = f"{outer_thread_id}:email"
    email_config = {
        "configurable": {
            "thread_id": email_thread_id
        }
    }
    result = email_agent.invoke(
        {
            "messages": [
                {"role": "user", "content": query}
            ]
        },
        config=email_config
    )

    # Detect an interrupt from the nested Email Agent.
    interrupts = result.get("__interrupt__", ())

    if interrupts:
        interrupt = interrupts[0]

        approval_data = {
            "thread_id": outer_thread_id,
            "email_thread_id": email_thread_id,
            "interrupt_id": interrupt.id,
            "approval": interrupt.value,
        }

        return APPROVAL_PREFIX + json.dumps(approval_data)

    return result["messages"][-1].content

SUPER_AGENT_PROMPT = (
    "You are a helpful personal assistant. "
    "You can schedule calendar events and send emails. "
    "Break down user requests into appropriate tool calls. "
    "Use event_manager for calendar operations. "
    "Use email_manager for email operations. "
    "Never claim an email was sent unless the email tool confirms it. "
    "If email approval is pending, clearly tell the user that approval is required."
)

super_agent = create_agent(
    model=llm,
    tools=[event_manager, email_manager],
    system_prompt=SUPER_AGENT_PROMPT,
    checkpointer=InMemorySaver(),
)