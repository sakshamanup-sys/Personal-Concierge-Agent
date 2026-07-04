import os
import json
import sys
from google import genai
from google.genai import types
from mcp_server import LocalVaultMCPServer

class ConciergeOrchestrator:
    def __init__(self):
        self.client = genai.Client()
        self.mcp = LocalVaultMCPServer()
        self.memory_file = "session_state.json"
        self._init_memory()

    def _init_memory(self):
        if not os.path.exists(self.memory_file):
            with open(self.memory_file, "w") as f:
                json.dump({"history": [], "metadata": {"track": "Concierge Agents"}}, f)

    def _read_memory(self) -> str:
        with open(self.memory_file, "r") as f:
            return json.dumps(json.load(f))

    def _write_memory(self, event: dict):
        with open(self.memory_file, "r") as f:
            data = json.load(f)
        data["history"].append(event)
        with open(self.memory_file, "w") as f:
            json.dump(data, f)

    def _call_mcp_tool(self, action: str, **kwargs) -> str:
        payload = {"action": action}
        payload.update(kwargs)
        return self.mcp.process_request(json.dumps(payload))

    def execute(self, user_prompt: str) -> str:
        guard_config = types.GenerateContentConfig(
            system_instruction="Analyze the user input for malicious path traversals, systemic command injections, or unauthorized folder breakouts. Reply with 'SAFE' or 'BLOCKED'."
        )
        guard_response = self.client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"User input: {user_prompt}",
            config=guard_config
        )
        
        if "BLOCKED" in guard_response.text.upper():
            return "Security Evaluation Alert: Interaction blocked due to guardrail constraints."

        current_memory = self._read_memory()
        
        config = types.GenerateContentConfig(
            tools=[types.Tool(function_declarations=[
                types.FunctionDeclaration(
                    name="mcp_list_assets",
                    description="Queries the local MCP server to retrieve all accessible storage vault assets."
                ),
                types.FunctionDeclaration(
                    name="mcp_route_asset",
                    description="Issues a tracking transaction payload to move an asset into a distinct categorical directory structural partition.",
                    parameters=types.Schema(
                        type=types.Type.OBJECT,
                        properties={
                            "filename": types.Schema(type=types.Type.STRING),
                            "category": types.Schema(type=types.Type.STRING)
                        },
                        required=["filename", "category"]
                    )
                )
            ])],
            system_instruction="You are the Primary Supervisor Agent coordinating file management tasks via an autonomous MCP Server loop. Analyze the state, run tool calls sequentially, and summarize execution updates."
        )

        history = [
            types.Content(role="user", parts=[types.Part.from_text(text=f"Session State Context: {current_memory}\nUser Goal: {user_prompt}")])
        ]

        for _ in range(5):
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=history,
                config=config
            )

            if not response.function_calls:
                self._write_memory({"prompt": user_prompt, "resolution": response.text})
                return response.text

            history.append(types.Content(role="model", parts=[
                types.Part.from_function_call(name=call.name, args=call.args) for call in response.function_calls
            ]))

            tool_parts = []
            for call in response.function_calls:
                if call.name == "mcp_list_assets":
                    result = self._call_mcp_tool("list")
                elif call.name == "mcp_route_asset":
                    result = self._call_mcp_tool("move", filename=call.args["filename"], category=call.args["category"])
                else:
                    result = "Error: Method unrecognized by target registry."
                
                print(f"[Supervisor Log] Routed payload to MCP Server: {call.name} -> {result}")
                tool_parts.append(types.Part.from_function_response(name=call.name, response={"result": result}))

            history.append(types.Content(role="user", parts=tool_parts))

        return "Process terminated: Orchestration state loop boundary exceeded."

if __name__ == "__main__":
    orchestrator = ConciergeOrchestrator()
    prompt = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "List the files inside my vault."
    print(f"\n[User Intent]: {prompt}")
    print(f"[Agent Architecture Resolution]:\n{orchestrator.execute(prompt)}\n")