# Hand Cricket Game

A gesture-based hand cricket game implemented in Python using OpenCV and MediaPipe for real-time hand tracking and gesture recognition.

## Features

- **Gesture-based Toss**: Rock-Paper-Scissors using hand gestures
- **Batting/Bowling Phase**: Show fingers (1-6) or thumb up for runs
- **Single Player Mode**: Play against the computer
- **Multiplayer Mode**: Connect two devices over Wi-Fi
- **Real-time GUI**: OpenCV window with live video feed and game status

## Installation

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Ensure you have a webcam connected.

## How to Play

### Toss Phase
- Show hand gestures for Rock, Paper, Scissors:
  - **Rock**: Closed fist (0 fingers)
  - **Paper**: Open palm (5 fingers)
  - **Scissors**: 2 fingers up

### Gameplay Phase
- Show fingers to represent runs:
  - 1 finger → 1 run
  - 2 fingers → 2 runs
  - 3 fingers → 3 runs
  - 4 fingers → 4 runs
  - 5 fingers → 5 runs
  - Thumb up → 6 runs

- If both players show the same gesture, it's OUT!
- The game continues until OUT.

## Running the Game

### Single Player
```bash
python main.py
```

### Multiplayers
1. On the server device:
   - Set `game_mode` to `multiplayer` in `config.json`
   - Run `python main.py`

2. On the client device:
   - Set the server IP in `config.json`
   - Run `python main.py`

## Configuration

Edit `config.json` to customize:
- Game mode (single_player/multiplayer)
- Network settings (host, port)
- Sound and timer settings

## Project Structure

- `main.py`: Main game execution script
- `toss.py`: Toss logic and gesture detection
- `gameplay.py`: Batting/Bowling game logic
- `multiplayer.py`: Multiplayer handling
- `gesture_recognition.py`: Hand detection and finger counting
- `gui.py`: GUI rendering
- `config.py`: Game constants
- `utils.py`: Utility functions
- `assets/`: Images and resources

## Requirements

- Python 3.7+
- OpenCV
- MediaPipe
- Webcam

## Controls

- Press 'q' to quit during gameplay
- Press 'r' to restart (if implemented)

## Future Enhancements

- Sound effects
- Countdown timer
- Match summary saving
- Improved gesture recognition accuracy
