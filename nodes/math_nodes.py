import os
import json
import re
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# The algorithm list is large, so we will pass a summarized version in the system prompt 
# to keep context usage efficient while giving Gemma the exact names and descriptions.

class NeuralMathArtist:
    def __init__(self):
        self.client = None
        self.api_key = os.getenv("GOOGLE_API_KEY")

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "algorithm_selection": ("STRING", {"default": "31, 20", "multiline": False}),
                "instruction": ("STRING", {"multiline": True, "default": "Create a procedural landscape with cellular structures and organic noise."}),
                "model_name": (["gemma-3-27b-it", "gemma-3-12b-it", "gemma-3-4b-it"], {"default": "gemma-3-27b-it"}),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("math_logic", "python_snippet", "visual_prompt")
    FUNCTION = "synthesize"
    CATEGORY = "Neural Suite/Math"

    def synthesize(self, algorithm_selection, instruction, model_name):
        if not self.api_key:
            return ("Error: API Key missing", "", "")

        if self.client is None:
            self.client = genai.Client(api_key=self.api_key)

        # Load dynamic reference if available
        base_path = os.path.dirname(os.path.dirname(__file__))
        csv_path = os.path.join(base_path, "graphics_algorithms_reference.csv")
        extra_context = ""
        if os.path.exists(csv_path):
            try:
                import csv
                with open(csv_path, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    algos = [f"{row['ID']}: {row['Algorithm']} - {row['Description']} (Core Math: {row['Core_Logic']})" for row in reader]
                    extra_context = "Dynamic Algorithm List with Core Mathematics:\n" + "\n".join(algos)
            except Exception as e:
                extra_context = f"Error loading CSV: {str(e)}"

        system_prompt = f"""
        You are the 'Neural Math Artist'. Your expertise lies in classical graphics algorithms.
        
        {extra_context}

        Your task:
        1. Identify the algorithms requested in 'algorithm_selection' (indices or names).
        2. Combine them based on the 'instruction'.
        3. Output:
           - 'math_logic': A deep technical explanation of the mathematical intersection of these algorithms.
           - 'python_snippet': A Python/NumPy logic snippet or pseudo-code implementing the core idea.
           - 'visual_prompt': A translated prompt for an image generator (like Stable Diffusion) that captures the essence of these mathematics.
        
        Format your response as a JSON object:
        {{
          "math_logic": "...",
          "python_snippet": "...",
          "visual_prompt": "..."
        }}
        """

        user_content = f"Selection: {algorithm_selection}\nInstruction: {instruction}"

        try:
            response = self.client.models.generate_content(
                model=model_name,
                contents=user_content,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.4,
                )
            )
            
            text = response.text
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if match:
                data = json.loads(match.group(0))
                return (
                    data.get("math_logic", "Logic could not be generated."),
                    data.get("python_snippet", "# No code generated."),
                    data.get("visual_prompt", "Visual prompt generation failed.")
                )
            return (f"JSON Error: {text}", "", "")
        except Exception as e:
            return (f"API Error: {str(e)}", "", "")

class NeuralAlgorithmicRenderer:
    def __init__(self):
        self.client = None
        self.api_key = os.getenv("GOOGLE_API_KEY")

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "algorithm_selection": ("STRING", {"default": "37", "multiline": False}),
                "width": ("INT", {"default": 512, "min": 64, "max": 2048}),
                "height": ("INT", {"default": 512, "min": 64, "max": 2048}),
                "instruction": ("STRING", {"multiline": True, "default": "Generate a Mandelbrot set with a custom color gradient."}),
                "model_name": (["gemma-3-27b-it", "gemma-3-12b-it", "gemma-3-4b-it"], {"default": "gemma-3-27b-it"}),
            }
        }

    RETURN_TYPES = ("IMAGE", "MASK", "STRING")
    RETURN_NAMES = ("image", "mask", "code_log")
    FUNCTION = "render"
    CATEGORY = "Neural Suite/Math"

    def render(self, algorithm_selection, width, height, instruction, model_name):
        import torch
        import numpy as np
        
        if not self.api_key:
            return (torch.zeros((1, height, width, 3)), torch.zeros((1, height, width)), "Error: API Key missing")

        if self.client is None:
            self.client = genai.Client(api_key=self.api_key)

        # Load dynamic reference if available
        base_path = os.path.dirname(os.path.dirname(__file__))
        csv_path = os.path.join(base_path, "graphics_algorithms_reference.csv")
        extra_context = ""
        if os.path.exists(csv_path):
            try:
                import csv
                with open(csv_path, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    # For rendering, we include the Core Logic to ensure accurate NumPy implementation
                    algos = [f"{row['ID']}: {row['Algorithm']} (Math: {row['Core_Logic']})" for row in reader]
                    extra_context = "Reference Algorithms and Core Logic:\n" + "; ".join(algos)
            except Exception as e:
                extra_context = f"Error loading CSV: {str(e)}"

        system_prompt = f"""
        You are the 'Neural Algorithmic Renderer'. Your role is to generate Python code that uses NumPy to create an image array based on graphics algorithms.
        
        {extra_context}
        
        Target Resolution: {width}x{height}
        Selection: {algorithm_selection}
        
        YOU MUST OUTPUT A VALID JSON BLOCK with:
        - "explanation": Short reasoning of the mathematical approach.
        - "python_code": Executable Python code. The code MUST define a function named `generate_image(width, height)` that returns a NumPy array of shape (height, width, 3) with values in range [0, 1].
        
        Rules:
        1. Use `numpy` for all math.
        2. Do not use external libraries other than `numpy` and `math`.
        3. Be efficient.
        4. Focus on the algorithms requested.
        """

        try:
            response = self.client.models.generate_content(
                model=model_name,
                contents=instruction,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.2,
                )
            )
            
            text = response.text
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if not match:
                return (torch.zeros((1, height, width, 3)), torch.zeros((1, height, width)), f"Json Error: {text}")
                
            data = json.loads(match.group(0))
            code = data.get("python_code", "")
            
            # Safety: Basic check (very limited, but better than nothing)
            if "os." in code or "sys." in code or "open(" in code:
                 return (torch.zeros((1, height, width, 3)), torch.zeros((1, height, width)), "Safety Error: Restricted keywords found.")

            # Execute the code in a restricted namespace
            local_vars = {"np": np, "math": math}
            exec(code, {"__builtins__": {}}, local_vars)
            
            if "generate_image" not in local_vars:
                return (torch.zeros((1, height, width, 3)), torch.zeros((1, height, width)), "Execution Error: generate_image function missing.")
                
            img_array = local_vars["generate_image"](width, height)
            
            # Validate shape and range
            if img_array.shape != (height, width, 3):
                 return (torch.zeros((1, height, width, 3)), torch.zeros((1, height, width)), f"Shape Error: Expected {(height, width, 3)}, got {img_array.shape}")

            # Convert to ComfyUI format (B, H, W, C)
            img_tensor = torch.from_numpy(img_array).float().unsqueeze(0)
            
            # Create a simple mask from luminosity
            mask_array = np.mean(img_array, axis=2)
            mask_tensor = torch.from_numpy(mask_array).float().unsqueeze(0)
            
            return (img_tensor, mask_tensor, data.get("explanation", "Rendered successfully."))
            
        except Exception as e:
            return (torch.zeros((1, height, width, 3)), torch.zeros((1, height, width)), f"Error: {str(e)}")
