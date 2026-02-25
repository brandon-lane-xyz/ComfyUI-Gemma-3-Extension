import json
import os

class NeuralCache:
    def __init__(self):
        self.cache = []

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "append_interaction": ("BOOLEAN", {"default": True}),
                "clear_cache": ("BOOLEAN", {"default": False}),
                "save_to_file": ("BOOLEAN", {"default": False}),
                "filename": ("STRING", {"default": "default_memory.json"}),
            },
            "optional": {
                "chat_history": ("CHAT_HISTORY",),
                "new_interaction": ("CHAT_HISTORY",),
            }
        }

    RETURN_TYPES = ("CHAT_HISTORY", "STRING")
    RETURN_NAMES = ("history", "formatted_text")
    FUNCTION = "manage_cache"
    CATEGORY = "Neural Suite/Memory"

    def manage_cache(self, append_interaction, clear_cache, save_to_file, filename, chat_history=None, new_interaction=None):
        base_path = os.path.dirname(os.path.dirname(__file__))
        memory_dir = os.path.join(base_path, "memory")
        if not os.path.exists(memory_dir):
            os.makedirs(memory_dir)
        
        file_path = os.path.join(memory_dir, filename)

        # Initialize: Priority 1: Clear, Priority 2: Input Link, Priority 3: File
        if clear_cache:
            self.cache = []
        elif chat_history is not None:
            self.cache = chat_history
        elif os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    self.cache = json.load(f)
            except:
                self.cache = []
        else:
            self.cache = []

        # Append if requested
        if append_interaction and new_interaction:
            if not self.cache or self.cache[-1] != new_interaction[-1]:
                self.cache.extend(new_interaction)

        # Save to file
        if save_to_file:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(self.cache, f, indent=4)
            except Exception as e:
                print(f"NeuralCache: Failed to save to {filename}: {str(e)}")

        # Format as string
        formatted_text = ""
        for msg in self.cache:
            role = msg.get("role", "unknown")
            text = msg.get("parts", [{}])[0].get("text", "")
            formatted_text += f"{role.upper()}: {text}\n\n"

        return (self.cache, formatted_text)

NODE_CLASS_MAPPINGS = {
    "NeuralCache": NeuralCache
}
