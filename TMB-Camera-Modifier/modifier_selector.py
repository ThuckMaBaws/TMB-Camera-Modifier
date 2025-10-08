import os
import json
import random

class ModifierSelector:
    def __init__(self):
        # Load JSON once during initialization
        json_path = os.path.join(os.path.dirname(__file__), "camera_modifier_library_expanded_v2.json")
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.data = data["cameras_and_lenses"]
        self.modifier_map = {entry["name"]: entry for entry in self.data}

        # Collect all unique traits and best_for tags
        self.all_traits = sorted({trait for entry in self.data for trait in entry.get("traits", [])})
        self.all_best_for = sorted({tag for entry in self.data for tag in entry.get("best_for", [])})

    @classmethod
    def INPUT_TYPES(cls):
        # Load JSON again for dropdown population
        json_path = os.path.join(os.path.dirname(__file__), "camera_modifier_library_expanded_v2.json")
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        entries = data["cameras_and_lenses"]

        all_names = [entry["name"] for entry in entries]
        all_traits = sorted({trait for entry in entries for trait in entry.get("traits", [])})
        all_best_for = sorted({tag for entry in entries for tag in entry.get("best_for", [])})

        return {
            "required": {
                "filter_by_best_for": (["None"] + all_best_for,),
                "randomize": ("BOOLEAN", {"default": False}),
                "camera_setup": (all_names,),
                "traits": ([*all_traits],),
                "best_for": ([*all_best_for],),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("modifier", "traits", "best_for", "camera_name", "full_prompt")
    FUNCTION = "get_modifier"
    CATEGORY = "TMB Camera Modifier"

    def get_modifier(self, filter_by_best_for, randomize, camera_setup, traits, best_for):
        # Filter setups if requested
        filtered_setups = []
        if filter_by_best_for != "None":
            filtered_setups = [
                name for name, entry in self.modifier_map.items()
                if filter_by_best_for in entry.get("best_for", [])
            ]
        else:
            filtered_setups = list(self.modifier_map.keys())

        # Randomize if requested
        if randomize and filtered_setups:
            camera_setup = random.choice(filtered_setups)

        # Get modifier and metadata
        entry = self.modifier_map.get(camera_setup, {})
        modifier = entry.get("modifier", "")

        # Ensure traits and best_for are lists
        traits_list = traits if isinstance(traits, list) else [traits]
        best_for_list = best_for if isinstance(best_for, list) else [best_for]

        traits_str = ", ".join(str(t) for t in traits_list)
        best_for_str = ", ".join(str(b) for b in best_for_list)

        # Combine everything into a full prompt string
        full_prompt = ", ".join(filter(None, [modifier, traits_str, best_for_str]))

        return (modifier, traits_str, best_for_str, camera_setup, full_prompt)

NODE_CLASS_MAPPINGS = {
    "Camera Modifier Selector": ModifierSelector
}