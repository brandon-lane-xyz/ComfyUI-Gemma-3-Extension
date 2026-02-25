import re

class NeuralRouter:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "text_input": ("STRING", {"forceInput": True}),
                "condition_keyword": ("STRING", {"default": "Cyberpunk"}),
                "case_sensitive": ("BOOLEAN", {"default": False}),
            }
        }

    RETURN_TYPES = ("BOOLEAN", "STRING", "STRING")
    RETURN_NAMES = ("match", "text_if_true", "text_if_false")
    FUNCTION = "route"
    CATEGORY = "Gemma3NeuralLink/Logic"

    def route(self, text_input, condition_keyword, case_sensitive):
        text = text_input if case_sensitive else text_input.lower()
        keyword = condition_keyword if case_sensitive else condition_keyword.lower()
        
        match = keyword in text
        return (match, text_input if match else "", "" if match else text_input)

class NeuralReformatter:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "text_input": ("STRING", {"forceInput": True}),
                "remove_newlines": ("BOOLEAN", {"default": True}),
                "strip_markdown": ("BOOLEAN", {"default": True}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("cleaned_text",)
    FUNCTION = "reformat"
    CATEGORY = "Gemma3NeuralLink/Logic"

    def reformat(self, text_input, remove_newlines, strip_markdown):
        cleaned = text_input
        
        if strip_markdown:
            # Remove bold, italics, and code blocks
            cleaned = re.sub(r'\*\*|\*|`|#', '', cleaned)
            # Remove basic markdown links
            cleaned = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', cleaned)
        
        if remove_newlines:
            cleaned = cleaned.replace('\n', ' ').replace('\r', '')
            cleaned = re.sub(r'\s+', ' ', cleaned).strip()
            
        return (cleaned,)

NODE_CLASS_MAPPINGS = {
    "NeuralRouter": NeuralRouter,
    "NeuralReformatter": NeuralReformatter
}
