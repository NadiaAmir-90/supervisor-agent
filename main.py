
# from superagent import super_agent
# from langgraph.types import Command
# from pprint import pprint


# def main():
#     query = (
#         "Schedule a meeting with the design team next Tuesday at 2pm for 1 hour, "
#         "and send them an email reminder about reviewing the new mockups."
#     )

#     config = {"configurable": {"thread_id": "6"}}

#     # First execution starts with the user's request.
#     stream_input = {
#         "messages": [{"role": "user", "content": query}]
#     }

#     while True:
#         stream = super_agent.stream_events(
#             stream_input,
#             config=config,
#             version="v3",
#         )

#         for kind, item in stream.interleave("messages", "tool_calls"):
#             if kind == "messages":
#                 for token in item.text:
#                     print(token, end="", flush=True)

#             elif kind == "tool_calls":
#                 print(f"\nTool call: {item.tool_name}({item.input})")

#         # If there is no interrupt, execution is complete.
#         if not stream.interrupted:
#             print("\n\nSupervisor agent execution completed!")
#             break

#         # Collect human decisions for pending interrupts.
#         resume = {}

#         for interrupt_ in stream.interrupts:
#             interrupt_data = interrupt_.value

#             action_requests = interrupt_data["action_requests"]
#             decisions = []

#             for action_request in action_requests:
#                 print("\n\nEmail approval required!")
#                 print("Action:", action_request["name"])
#                 print("Email details:")
#                 pprint(action_request["args"])

#                 choice = input(
#                     "\nApprove or reject this action? (yes/no): "
#                 ).strip().lower()

#                 if choice == "yes":
#                     decisions.append({"type": "approve"})

#                 else:
#                     decisions.append({
#                         "type": "reject",
#                         "message": "User rejected the email."
#                     })

#             resume[interrupt_.id] = {
#                 "decisions": decisions
#             }

#         # Resume the interrupted graph with the user's decisions.
#         stream_input = Command(resume=resume)

# if __name__ == "__main__":
#     main()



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
