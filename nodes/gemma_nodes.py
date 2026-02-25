import os
import asyncio
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

def get_api_key():
    return os.getenv("GOOGLE_API_KEY")

class Gemma3NeuralLink:
    def __init__(self):
        self.client = None
        self.api_key = os.getenv("GOOGLE_API_KEY")

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "user_prompt": ("STRING", {"multiline": True, "default": "Enter your prompt here..."}),
                "system_prompt": ("STRING", {"multiline": True, "default": "You are a helpful assistant specialized in image generation prompts."}),
                "model_name": (["gemma-3-27b-it", "gemma-3-12b-it", "gemma-3-4b-it"], {"default": "gemma-3-27b-it"}),
                "temperature": ("FLOAT", {"default": 0.7, "min": 0.0, "max": 2.0, "step": 0.1}),
                "max_tokens": ("INT", {"default": 1024, "min": 1, "max": 8192}),
            },
            "optional": {
                "history": ("CHAT_HISTORY",),
            }
        }

    RETURN_TYPES = ("STRING", "CHAT_HISTORY")
    RETURN_NAMES = ("text_output", "chat_history")
    FUNCTION = "generate"
    CATEGORY = "Gemma3NeuralLink"

    def generate(self, user_prompt, system_prompt, model_name, temperature, max_tokens, history=None):
        if not self.api_key:
            return ("Error: GOOGLE_API_KEY not found in environment.", history)

        if self.client is None:
            self.client = genai.Client(api_key=self.api_key)

        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=temperature,
            max_output_tokens=max_tokens,
        )

        try:
            # We use the blocking call to fit ComfyUI's standard execution model, 
            # though internally we could use async if we were handling UI updates differently.
            response = self.client.models.generate_content(
                model=model_name,
                contents=user_prompt,
                config=config
            )
            
            output_text = response.text
            
            # Simple history management for now: append current interaction
            new_history = history if history else []
            new_history.append({"role": "user", "parts": [{"text": user_prompt}]})
            new_history.append({"role": "model", "parts": [{"text": output_text}]})
            
            return (output_text, new_history)
        except Exception as e:
            return (f"Error during generation: {str(e)}", history)

# Utility for displaying in ComfyUI
NODE_CLASS_MAPPINGS = {
    "Gemma3NeuralLink": Gemma3NeuralLink
}
