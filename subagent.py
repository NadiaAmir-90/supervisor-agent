from dotenv import load_dotenv
load_dotenv()
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from datetime import date
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.types import Command
from langgraph.checkpoint.memory import InMemorySaver
llm = init_chat_model("groq:openai/gpt-oss-120b")
# print(llm)

@tool 
def create_event(title :str , start_time :str , end_time : str ,attendees: list[str], location: str = "")-> str:
    """Create a event . Require exact ISO datetime"""
    return (
    f"Event '{title}' created "
    f"from {start_time} to {end_time} "
    f"with {len(attendees)} attendees."
    )

@tool
def send_mail(to:list[str],body:str ,subject:str, cc: list[str] = [])->str:
    """ send a email via email API .Requires properly formatted address"""
    return f"Email sent to {",".join(to)} - subject {subject}"

@tool
def get_available_time_slot(attendees: list[str],date: str, duration_minutes: int)->list[str]:
    """Check calendar availability for given attendees on a specific date."""
    return ["09:00", "14:00", "16:00"]


EVENT_AGENT_PROMPT =(
    f"Today's date is {date.today().isoformat()}. "
    "You are a calendar scheduling assistant. "
    "Parse natural language scheduling requests (e.g., 'next Tuesday at 2pm') "
    "into proper ISO datetime formats. "
    "Use get_available_time_slot to check availability when needed. "
    "If there is no suitable time slot, stop and confirm unavailability in your response. "
    "Use create_event to schedule events. "
    "Always confirm what was scheduled in your final response."
)
event_agent = create_agent(
    model=llm ,
    tools =[create_event,get_available_time_slot],
    system_prompt = EVENT_AGENT_PROMPT, 
)

EMAIL_AGENT_PROMPT = (
    "You are an email assistant. "
    "Compose professional emails based on natural language requests. "
    "Extract recipient information and craft appropriate subject lines and body text. "
    "Use the send_mail tool to send the message. "
    "Always confirm what was sent in your final response."
)
email_agent = create_agent(
    model=llm,
    tools=[send_mail],
    system_prompt=EMAIL_AGENT_PROMPT,
    middleware = [
        HumanInTheLoopMiddleware (
            interrupt_on = {"send_mail": True},
            description_prefix="Outbound email pending approval",
        )
    ],
    checkpointer=InMemorySaver(),
)