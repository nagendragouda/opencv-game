import random
import json
import os

def load_config():
    """Load configuration from config.json"""
    config_path = os.path.join(os.path.dirname(__file__), 'config.json')
    with open(config_path, 'r') as f:
        return json.load(f)

def save_config(config):
    """Save configuration to config.json"""
    config_path = os.path.join(os.path.dirname(__file__), 'config.json')
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=4)

def get_random_choice(choices):
    """Get a random choice from a list"""
    return random.choice(choices)

def calculate_score(runs):
    """Calculate total score from list of runs"""
    return sum(runs)

def is_out(player_gesture, opponent_gesture):
    """Check if player is out based on gestures"""
    return player_gesture == opponent_gesture

def validate_gesture(gesture, gesture_type):
    """Validate if gesture is valid for the given type"""
    if gesture_type == 'toss':
        return gesture in ['rock', 'paper', 'scissors']
    elif gesture_type == 'runs':
        return gesture in [1, 2, 3, 4, 5, 6]
    return False
