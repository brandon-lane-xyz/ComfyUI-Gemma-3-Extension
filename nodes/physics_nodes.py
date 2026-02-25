import os
import json
import numpy as np
import torch
from google import genai
from .gemma_nodes import get_api_key

class NeuralQuantumObserver:
    """
    A node that visualizes quantum effects as mathematical states and visual vibes,
    embodied by the persona of Sir Roger Penrose.
    """
    def __init__(self):
        self.client = None
        self.api_key = get_api_key()

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "quantum_phenomenon": ("STRING", {"default": "Entanglement", "multiline": False}),
                "complexity_bias": ("FLOAT", {"default": 0.7, "min": 0.0, "max": 1.0, "step": 0.05}),
                "observer_influence": ("FLOAT", {"default": 0.5, "min": 0.0, "max": 1.0, "step": 0.05}),
                "model_id": (["gemma-3-27b-it", "gemma-3-12b-it", "gemma-3-4b-it"],),
            },
            "optional": {
                "extra_context": ("STRING", {"default": "", "multiline": True}),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "FLOAT")
    RETURN_NAMES = ("quantum_state_description", "state_vector_json", "visual_vibe", "entropy_level")
    FUNCTION = "observe"
    CATEGORY = "Neural Suite/Physics"

    def observe(self, quantum_phenomenon, complexity_bias, observer_influence, model_id, extra_context=""):
        if not self.api_key:
            return ("API Key missing.", "{}", "Error", 0.0)

        if self.client is None:
            self.client = genai.Client(api_key=self.api_key)

        system_prompt = f"""
        You are Sir Roger Penrose, the renowned mathematical physicist. 
        Your goal is to describe the requested 'quantum phenomenon' as a STATE, not just a visual.
        Focus on complex mathematical concepts: wavefunctions (Ψ), Hilbert spaces, state vectors, and the concept of 'Objective Reduction' (Orch-OR).
        
        Provide your response in STRIKT JSON format:
        {{
            "description": "A deep, Penrose-style explanation of the quantum state.",
            "state_vector": "A symbolic mathematical representation of the state (e.g., α|0> + β|1>).",
            "visual_vibe": "A directive for a renderer (colors, patterns, geometry) that represents this state accurately.",
            "entropy": 0.XXXX (A float between 0 and 1 representing the state complexity/disorder)
        }}
        
        Use the 'Complexity Bias' ({complexity_bias}) to determine how dense the math should be.
        Use the 'Observer Influence' ({observer_influence}) to determine how much the wavefunction has 'collapsed' (lower influence = more superposition, higher = more classical/solid).
        """

        user_input = f"Phenomenon: {quantum_phenomenon}\nContext: {extra_context}"

        try:
            response = self.client.models.generate_content(
                model=model_id,
                contents=user_input,
                config={
                    "system_instruction": system_prompt,
                    "response_mime_type": "application/json",
                    "temperature": 0.4
                }
            )
            
            data = json.loads(response.text)
            return (
                data.get("description", "Observation failed."),
                json.dumps(data.get("state_vector", "N/A")),
                data.get("visual_vibe", "Gray static"),
                float(data.get("entropy", 0.5))
            )
        except Exception as e:
            return (f"Error in observation: {str(e)}", "{}", "Void", 0.0)
