# # ─────────────────────────────────────────────
# # RUNNER — agentic loop (LLM ↔ tools)
# # ─────────────────────────────────────────────

# import os
# import json
# import anthropic

# from .prompts import SYSTEM_PROMPT
# from .tools import TOOL_DEFINITIONS, dispatch_tool


# client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY", ""))


# # ─────────────────────────────────────────────
# # run_agent — takes full conversation history, returns reply
# # ─────────────────────────────────────────────

# def run_agent(messages, session_id=""):
#     response = client.messages.create(
#         model      = "claude-opus-4-5",
#         max_tokens = 1024,
#         system     = SYSTEM_PROMPT,
#         tools      = TOOL_DEFINITIONS,
#         messages   = messages,
#     )

#     # ── agentic loop ──────────────────────────
#     while response.stop_reason == "tool_use":
#         tool_results = []

#         for block in response.content:
#             if block.type != "tool_use":
#                 continue

#             tool_result = dispatch_tool(block.name, block.input, session_id)

#             tool_results.append({
#                 "type":       "tool_result",
#                 "tool_use_id": block.id,
#                 "content":    json.dumps(tool_result),
#             })

#         # append assistant turn + tool results to history
#         messages = messages + [
#             {"role": "assistant", "content": response.content},
#             {"role": "user",      "content": tool_results},
#         ]

#         # call LLM again with tool results
#         response = client.messages.create(
#             model      = "claude-opus-4-5",
#             max_tokens = 1024,
#             system     = SYSTEM_PROMPT,
#             tools      = TOOL_DEFINITIONS,
#             messages   = messages,
#         )

#     # ── extract final text reply ──────────────
#     reply = ""
#     for block in response.content:
#         if hasattr(block, "text"):
#             reply += block.text

#     return reply, messages


# # ─────────────────────────────────────────────
# # build_user_message — wrap plain text into message format
# # ─────────────────────────────────────────────

# def build_user_message(text):
#     return {"role": "user", "content": text}






# ─────────────────────────────────────────────
# RUNNER — agentic loop using Azure OpenAI
# ─────────────────────────────────────────────

import os
import json
from openai import AzureOpenAI

from .prompts import SYSTEM_PROMPT
from .tools import TOOL_DEFINITIONS, dispatch_tool


client = AzureOpenAI(
    api_key        = os.getenv("AZURE_OPENAI_API_KEY"),
    api_version    = os.getenv("API_VERSION"),
    azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT"),
)

DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")


# ─────────────────────────────────────────────
# run_agent — takes full conversation history, returns reply
# ─────────────────────────────────────────────

def run_agent(messages, session_id=""):
    response = client.chat.completions.create(
        model       = DEPLOYMENT,
        messages    = [{"role": "system", "content": SYSTEM_PROMPT}] + messages,
        tools       = TOOL_DEFINITIONS,
        tool_choice = "auto",
        max_tokens  = 1024,
    )

    # ── agentic loop ──────────────────────────
    while response.choices[0].finish_reason == "tool_calls":
        assistant_msg = response.choices[0].message
        tool_calls    = assistant_msg.tool_calls
        tool_results  = []

        for call in tool_calls:
            name   = call.function.name
            args   = json.loads(call.function.arguments)
            result = dispatch_tool(name, args, session_id)

            tool_results.append({
                "role":         "tool",
                "tool_call_id": call.id,
                "content":      json.dumps(result),
            })

        # serialize assistant message to plain dict — never append SDK object
        serialized_assistant = {
            "role":       "assistant",
            "content":    assistant_msg.content or "",
            "tool_calls": [
                {
                    "id":       tc.id,
                    "type":     "function",
                    "function": {
                        "name":      tc.function.name,
                        "arguments": tc.function.arguments,
                    }
                }
                for tc in tool_calls
            ]
        }

        messages = messages + [serialized_assistant] + tool_results

        response = client.chat.completions.create(
            model       = DEPLOYMENT,
            messages    = [{"role": "system", "content": SYSTEM_PROMPT}] + messages,
            tools       = TOOL_DEFINITIONS,
            tool_choice = "auto",
            max_tokens  = 1024,
        )

    # ── final reply ───────────────────────────
    reply = response.choices[0].message.content or ""

    messages = messages + [{"role": "assistant", "content": reply}]

    return reply, messages


# ─────────────────────────────────────────────
# build_user_message — wrap plain text into message format
# ─────────────────────────────────────────────

def build_user_message(text):
    return {"role": "user", "content": text}