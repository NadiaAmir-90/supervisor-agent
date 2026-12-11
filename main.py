import json
from langgraph.types import Command
from superagent import (
    super_agent,
    email_agent,
    APPROVAL_PREFIX,
)

def run_agent(query: str, thread_id: str):

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    result = super_agent.invoke(
        {
            "messages": [
                {"role": "user", "content": query}
            ]
        },
        config=config
    )

    # Check whether email_manager returned an approval request.
    for message in result["messages"]:

        if (
            getattr(message, "name", None) == "email_manager"
            and isinstance(message.content, str)
            and message.content.startswith(APPROVAL_PREFIX)
        ):

            approval_data = json.loads(
                message.content[len(APPROVAL_PREFIX):]
            )

            action_requests = approval_data["approval"].get(
                "action_requests", []
            )

            return {
                "status": "approval_required",
                "thread_id": thread_id,
                "approval": action_requests,
            }

    return {
        "status": "completed",
        "response": result["messages"][-1].content,
    }


def resume_email(thread_id: str, decision: str):

    email_thread_id = f"{thread_id}:email"

    config = {
        "configurable": {
            "thread_id": email_thread_id
        }
    }

    if decision == "approve":

        decisions = [
            {"type": "approve"}
        ]

    elif decision == "reject":

        decisions = [
            {
                "type": "reject",
                "message": "The user rejected this email."
            }
        ]

    else:
        raise ValueError("Decision must be approve or reject.")

    result = email_agent.invoke(
        Command(
            resume={
                "decisions": decisions
            }
        ),
        config=config
    )

    interrupts = result.get("__interrupt__", ())

    if interrupts:
        return {
            "status": "approval_required",
            "approval": interrupts[0].value.get(
                "action_requests", []
            ),
        }

    return {
        "status": "completed",
        "response": result["messages"][-1].content,
    }