# Game constants and configuration

# Gesture mappings for toss
GESTURES_TOSS = {
    'rock': 'closed_hand',
    'paper': 'open_palm',
    'scissors': 'two_fingers'
}

# Gesture mappings for runs
GESTURES_RUNS = {
    1: 'one_finger',
    2: 'two_fingers',
    3: 'three_fingers',
    4: 'four_fingers',
    5: 'five_fingers',
    6: 'thumb_up'
}

# Game rules
MAX_RUNS_PER_TURN = 6
OUT_ON_SAME_GESTURE = True

# Network settings for multiplayer
DEFAULT_HOST = 'localhost'
DEFAULT_PORT = 12345

# GUI settings
WINDOW_NAME = 'Hand Cricket Game'
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

# Camera settings
CAMERA_INDEX = 0

# Computer decision settings
COMPUTER_CHOICES = ['bat', 'bowl']
