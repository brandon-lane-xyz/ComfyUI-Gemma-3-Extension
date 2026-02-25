import os
import json
import re
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

class NeuralControlHub:
    def __init__(self):
        self.client = None
        self.api_key = os.getenv("GOOGLE_API_KEY")

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "instruction": ("STRING", {"multiline": True, "default": "Optimize the image parameters for a dramatic cinematic look."}),
                "context": ("STRING", {"multiline": True, "default": ""}),
                "model_name": (["gemma-3-27b-it", "gemma-3-12b-it", "gemma-3-4b-it"], {"default": "gemma-3-27b-it"}),
            },
            "optional": {
                "current_float_a": ("FLOAT", {"default": 1.0, "forceInput": True}),
                "current_float_b": ("FLOAT", {"default": 1.0, "forceInput": True}),
                "chat_history": ("CHAT_HISTORY",),
            }
        }

    RETURN_TYPES = ("STRING", "FLOAT", "FLOAT", "INT", "INT", "BOOLEAN")
    RETURN_NAMES = ("reasoning", "float_a", "float_b", "int_a", "int_b", "bool_toggle")
    FUNCTION = "control"
    CATEGORY = "Neural Suite/Control"

    def control(self, instruction, context, model_name, current_float_a=1.0, current_float_b=1.0, chat_history=None):
        if not self.api_key:
            return ("Error: API Key missing", 0.0, 0.0, 0, 0, False)

        if self.client is None:
            self.client = genai.Client(api_key=self.api_key)

        system_prompt = """
        You are the 'Neural Control Hub' for a ComfyUI workflow. Your goal is to analyze instructions and context, then determine the optimal numerical and logical parameters for other nodes.
        
        You MUST output a valid JSON block containing the following fields:
        - "reasoning": A short string explaining your decisions.
        - "float_a": A float value (e.g., for CFG, Denoise, or Strength).
        - "float_b": A second float value.
        - "int_a": An integer value (e.g., Steps, Seed, or Resolution).
        - "int_b": A second integer value.
        - "bool": A boolean toggle (true or false).

        Be precise. Match the vibe of the instruction.
        """
        
        user_msg = f"Instruction: {instruction}\nContext: {context}\nCurrent values (A: {current_float_a}, B: {current_float_b})"
        
        # Build contents including history if available
        contents = []
        if chat_history:
            contents.extend(chat_history)
        contents.append({"role": "user", "parts": [{"text": user_msg}]})

        try:
            response = self.client.models.generate_content(
                model=model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.3, # Precision focus
                )
            )
            
            text = response.text
            # Extract JSON from potential markdown packaging
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if match:
                data = json.loads(match.group(0))
                return (
                    data.get("reasoning", "Success"),
                    float(data.get("float_a", 0.0)),
                    float(data.get("float_b", 0.0)),
                    int(data.get("int_a", 0)),
                    int(data.get("int_b", 0)),
                    bool(data.get("bool", False))
                )
            return (f"JSON Parse Error: {text}", 0.0, 0.0, 0, 0, False)
        except Exception as e:
            return (f"API Error: {str(e)}", 0.0, 0.0, 0, 0, False)
