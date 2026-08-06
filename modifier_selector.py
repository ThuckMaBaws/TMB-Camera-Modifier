import os
import json
import random

# Shot-angle / camera-position library. Kept separate from the JSON camera/lens
# data since angle is orthogonal to gear -- any camera+lens combo can be shot
# from any angle. Phrases are written as full descriptive sentences rather than
# bare tags since Krea2's Qwen3-VL text encoder parses natural language much
# more reliably than short keyword tags.
SHOT_ANGLES = {
    "None": "",
    "Eye-level shot": "eye-level shot, camera at the subject's eye height, straight-on perspective",
    "Low-angle shot": "low-angle shot, the camera is positioned low to the ground, tilted upward, looking up at the subject",
    "High-angle shot": "high-angle shot, the camera is elevated above the subject, angled downward",
    "Bird's-eye / top-down": "bird's-eye view, overhead shot, camera positioned directly above the subject looking straight down",
    "Worm's-eye view": "worm's-eye view, extreme low angle, camera placed at ground level looking almost straight up",
    "Dutch angle": "Dutch angle, the camera is tilted diagonally, creating a slanted horizon line",
    "Over-the-shoulder": "over-the-shoulder shot, camera positioned behind and slightly to the side of a foreground subject",
    "Extreme close-up": "extreme close-up shot, camera very close to the subject, tightly framed",
    "Close-up": "close-up shot, camera framing the subject's head and shoulders",
    "Medium shot": "medium shot, camera framing the subject from the waist up",
    "Full body / full-length shot": "full body shot, full-length shot, the entire subject visible from head to feet",
    "Wide / establishing shot": "wide shot, establishing shot, camera positioned at a distance, subject and surrounding environment both visible",
    "Extreme long shot": "extreme long shot, camera very far from the subject, subject small within a large environment",
    "Aerial / drone shot": "aerial shot, drone shot, camera high above the scene looking down at an angle",
    "Three-quarter angle": "three-quarter angle shot, camera positioned at a 45-degree angle to the subject",
    "Profile / side view": "profile shot, side view, camera positioned directly to the side of the subject",
    "Back view": "back view, camera positioned behind the subject, facing away from the lens",
}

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
                "shot_angle": (list(SHOT_ANGLES.keys()), {"default": "None"}),
                "randomize_angle": ("BOOLEAN", {"default": False}),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("modifier", "traits", "best_for", "camera_name", "angle", "full_prompt")
    FUNCTION = "get_modifier"
    CATEGORY = "TMB Camera Modifier"

    def get_modifier(self, filter_by_best_for, randomize, camera_setup, traits, best_for, shot_angle="None", randomize_angle=False):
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

        # Resolve shot angle (optionally randomized, excluding "None" so a
        # random pull always yields an actual angle description)
        if randomize_angle:
            angle_choices = [k for k in SHOT_ANGLES.keys() if k != "None"]
            shot_angle = random.choice(angle_choices)
        angle_str = SHOT_ANGLES.get(shot_angle, "")

        # Combine everything into a full prompt string
        full_prompt = ", ".join(filter(None, [modifier, angle_str, traits_str, best_for_str]))

        return (modifier, traits_str, best_for_str, camera_setup, angle_str, full_prompt)

NODE_CLASS_MAPPINGS = {
    "Camera Modifier Selector": ModifierSelector
}