import google.generativeai as genai
from google.generativeai.types import FunctionDeclaration, Tool
from core.prompts import get_system_prompt

class AIHandler:
    def __init__(self, api_key):
        self.api_key = api_key
        self.nmap_tool = self._create_nmap_tool()
        self.current_config = {} # Track current session config
        if api_key:
            genai.configure(api_key=api_key)
            self.model = self._setup_model()
            self.chat = None
        else:
            self.model = None

    def _create_nmap_tool(self):
        return Tool(
            function_declarations=[
                FunctionDeclaration(
                    name="execute_nmap",
                    description="Executes an Nmap command in the terminal and returns the output.",
                    parameters={
                        "type": "OBJECT",
                        "properties": {
                            "command": {
                                "type": "STRING",
                                "description": "The full nmap command string (e.g., 'nmap -sV 192.168.1.1')"
                            }
                        },
                        "required": ["command"]
                    }
                ),
                FunctionDeclaration(
                    name="report_analysis",
                    description="Reports the final analysis or intermediate findings to the user. Use this instead of plain text.",
                    parameters={
                        "type": "OBJECT",
                        "properties": {
                            "analysis": {
                                "type": "STRING",
                                "description": "The analysis text to display to the user."
                            }
                        },
                        "required": ["analysis"]
                    }
                )
            ]
        )

    def _setup_model(self, model_name="gemini-2.5-flash"):
        return genai.GenerativeModel(
            model_name=model_name,
            tools=[self.nmap_tool]
        )

    def start_new_session(self, mode, style, model_name="gemini-2.5-flash"):
        # Check if we can reuse the existing session
        new_config = {"mode": mode, "style": style, "model": model_name}
        if self.chat and self.current_config == new_config:
            return # Keep existing session

        if not self.model or self.current_config.get("model") != model_name:
            # Try to re-init if key was added later, but usually handled by caller
            if self.api_key:
                 genai.configure(api_key=self.api_key)
            else:
                raise ValueError("API Key not configured.")
            
            # Re-initialize model if model_name changed or first run
            # We also need to re-init if system prompt (mode/style) changed, 
            # but GenerativeModel doesn't support changing system_instruction easily without new instance
            system_instruction = get_system_prompt(mode, style)
            self.model = genai.GenerativeModel(
                model_name=model_name,
                tools=[self.nmap_tool],
                system_instruction=system_instruction
            )

        self.chat = self.model.start_chat(enable_automatic_function_calling=False) 
        self.current_config = new_config
        # We handle function calling manually to support the "Approve" flow.

    def reset_session(self):
        """Resets the current chat session."""
        self.chat = None
        self.current_config = {}

    def send_message(self, message):
        if not self.chat:
            raise ValueError("Chat session not started.")
        return self.chat.send_message(message)
    
    def send_tool_response(self, function_name, response_content):
        if not self.chat:
             raise ValueError("Chat session not started.")
        
        # Construct the tool response part
        # The SDK expects a specific format for tool outputs
        return self.chat.send_message(
            genai.protos.Content(
                parts=[
                    genai.protos.Part(
                        function_response=genai.protos.FunctionResponse(
                            name=function_name,
                            response={"content": response_content}
                        )
                    )
                ]
            )
        )
