import os
import torch
import numpy as np
from PIL import Image
import io
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

class NeuralVision:
    def __init__(self):
        self.client = None
        self.api_key = os.getenv("GOOGLE_API_KEY")

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "image": ("IMAGE",),
                "prompt": ("STRING", {"multiline": True, "default": "Describe this image in detail for a stable diffusion prompt."}),
                "model_name": (["gemma-3-27b-it", "gemma-3-12b-it", "gemma-3-4b-it"], {"default": "gemma-3-27b-it"}),
                "max_tokens": ("INT", {"default": 1024, "min": 1, "max": 4096}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("description",)
    FUNCTION = "analyze_image"
    CATEGORY = "Gemma3NeuralLink/Vision"

    def analyze_image(self, image, prompt, model_name, max_tokens):
        if not self.api_key:
            return ("Error: GOOGLE_API_KEY not found.",)

        if self.client is None:
            self.client = genai.Client(api_key=self.api_key)

        # Convert ComfyUI Tensor (B, H, W, C) to PIL Image
        # ComfyUI's image is a torch tensor in [0, 1] range
        i = 255. * image[0].cpu().numpy()
        img = Image.fromarray(np.clip(i, 0, 255).astype(np.uint8))
        
        # Save to bytes for Gemini API
        buffered = io.BytesIO()
        img.save(buffered, format="JPEG")
        
        try:
            # Gemma 3 and Gemini 2.0 support multimodal inputs
            response = self.client.models.generate_content(
                model=model_name,
                contents=[
                    prompt,
                    types.Part.from_bytes(data=buffered.getvalue(), mime_type="image/jpeg")
                ],
                config=types.GenerateContentConfig(
                    max_output_tokens=max_tokens,
                )
            )
            
            return (response.text,)
        except Exception as e:
            return (f"Error during vision analysis: {str(e)}",)

NODE_CLASS_MAPPINGS = {
    "NeuralVision": NeuralVision
}
