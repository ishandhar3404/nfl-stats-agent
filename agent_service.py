import os
import logging
from typing import List, Dict, Any, Optional
from google import genai
from google.genai import types
from stats_service import StatsService

logger = logging.getLogger(__name__)

class AgentService:
    def __init__(self, stats_service: StatsService):
        self.stats_service = stats_service
        self.api_key = os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not found in environment.")
        
        self.client = genai.Client(api_key=self.api_key)
        self.model_id = "gemini-3.5-flash-lite" # Using the latest flash model as per spec

    def get_tools(self):
        """Define tool schemas for Gemini."""
        return [
            types.Tool(
                function_declarations=[
                    types.FunctionDeclaration(
                        name="get_quarterback_stats",
                        description="Retrieves official regular-season statistics for an NFL quarterback in a specified season.",
                        parameters=types.Schema(
                            type="OBJECT",
                            properties={
                                "player_name": types.Schema(type="STRING", description="Full name of the quarterback."),
                                "season": types.Schema(type="INTEGER", description="NFL season year (e.g., 2024). Defaults to 2024 if not specified.")
                            },
                            required=["player_name"]
                        )
                    ),
                    types.FunctionDeclaration(
                        name="compare_quarterbacks",
                        description="Compares two NFL quarterbacks head-to-head for a given season across passing and rushing metrics.",
                        parameters=types.Schema(
                            type="OBJECT",
                            properties={
                                "player_a": types.Schema(type="STRING", description="Name of the first quarterback."),
                                "player_b": types.Schema(type="STRING", description="Name of the second quarterback."),
                                "season": types.Schema(type="INTEGER", description="NFL season year (e.g., 2024).")
                            },
                            required=["player_a", "player_b", "season"]
                        )
                    ),
                    types.FunctionDeclaration(
                        name="calculate_17_game_projection",
                        description="Calculates a quarterback's statistical pace scaled to a full 17-game NFL regular season.",
                        parameters=types.Schema(
                            type="OBJECT",
                            properties={
                                "player_name": types.Schema(type="STRING", description="Name of the quarterback."),
                                "season": types.Schema(type="INTEGER", description="NFL season year (e.g., 2024).")
                            },
                            required=["player_name", "season"]
                        )
                    )
                ]
            )
        ]

    def _execute_tool(self, call: types.FunctionCall) -> Dict[str, Any]:
        """Route tool calls to the StatsService."""
        name = call.name
        args = call.args
        
        logger.info(f"Executing tool: {name} with args: {args}")
        
        if name == "get_quarterback_stats":
            season = args.get("season", 2024)
            return self.stats_service.get_qb_stats(args["player_name"], season)
        elif name == "compare_quarterbacks":
            return self.stats_service.compare_qbs(args["player_a"], args["player_b"], args["season"])
        elif name == "calculate_17_game_projection":
            return self.stats_service.calculate_projection(args["player_name"], args["season"])
        
        return {"status": "error", "error": f"Unknown tool: {name}"}

    def chat(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """Stateless chat interface with automated tool execution loop."""
        # Convert simple message dicts to GenAI Content types
        contents = []
        for m in messages:
            contents.append(types.Content(role=m["role"], parts=[types.Part(text=m["content"])]))

        system_instruction = (
            "You are a professional NFL Statistics Agent. Use the provided tools to retrieve accurate data. "
            "Always identify the season and data source ('nflverse') in your answers. "
            "If stats are incomplete (less than 17 games), mention it. "
            "Be concise and professional. If a player is not found, suggest potential matches."
        )

        tool_calls_made = []
        
        try:
            # First attempt
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    tools=self.get_tools()
                )
            )

            # Function calling loop
            # The SDK handles multi-turn if we use a chat session, but since we are stateless, 
            # we manually handle the function call and response in the same turn if possible,
            # or return the tool result for the frontend to handle.
            # Actually, the Specs say 'automated tool execution loop' in backend.
            
            while response.candidates[0].content.parts and response.candidates[0].content.parts[0].function_call:
                call = response.candidates[0].content.parts[0].function_call
                result = self._execute_tool(call)
                
                tool_calls_made.append({
                    "tool": call.name,
                    "parameters": call.args,
                    "result": result
                })
                
                # Append the function call and response to contents for the next iteration
                contents.append(response.candidates[0].content)
                contents.append(types.Content(
                    role="user",
                    parts=[types.Part(function_response=types.FunctionResponse(name=call.name, response=result))]
                ))
                
                response = self.client.models.generate_content(
                    model=self.model_id,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        tools=self.get_tools()
                    )
                )

            return {
                "reply": response.text,
                "tool_calls": tool_calls_made,
                "status": "success"
            }

        except Exception as e:
            logger.error(f"Error in Gemini chat: {e}")
            return {
                "status": "error",
                "error": str(e)
            }
