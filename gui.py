import cv2
import numpy as np
from config import WINDOW_NAME, WINDOW_WIDTH, WINDOW_HEIGHT

GAME_SCREEN_NAME = 'Game Screen'
GAME_INFO_NAME = 'Game Info'

class GameGUI:
    def __init__(self):
        self.window_name = WINDOW_NAME
        cv2.namedWindow(GAME_SCREEN_NAME, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(GAME_SCREEN_NAME, WINDOW_WIDTH, WINDOW_HEIGHT)
        cv2.namedWindow(GAME_INFO_NAME, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(GAME_INFO_NAME, WINDOW_WIDTH, WINDOW_HEIGHT)
        self.last_details = None

    def display_frame(self, frame, text=None, score=None, details=None):
        """Display the current frame in two windows: Game Screen (just live feed), Game Info (all overlays)"""
        # Show live camera feed in 'Game Screen' (no overlays)
        cv2.imshow(GAME_SCREEN_NAME, frame)

        # Create GUI info frame with overlays
        info_frame = np.zeros((WINDOW_HEIGHT, WINDOW_WIDTH, 3), dtype=np.uint8)
        y_offset = 40
        if text:
            self.add_text(info_frame, text, (30, y_offset), font_scale=1.1, color=(0,255,0), thickness=2)
            y_offset += 40
        if score is not None:
            score_text = f"Score: {score}"
            self.add_text(info_frame, score_text, (30, y_offset), font_scale=1, color=(255,255,255), thickness=2)
            y_offset += 40
        if details:
            for line in details:
                self.add_text(info_frame, line, (30, y_offset), font_scale=0.8, color=(200,200,200), thickness=1)
                y_offset += 30
            self.last_details = details
        cv2.imshow(GAME_INFO_NAME, info_frame)
        return frame

    def add_text(self, frame, text, position, font_scale=1, color=(255, 255, 255), thickness=2):
        """Add text to the frame"""
        cv2.putText(frame, text, position, cv2.FONT_HERSHEY_SIMPLEX,
                    font_scale, color, thickness, cv2.LINE_AA)

    def show_instructions(self, frame):
        """Show game instructions in the Game Info window (do not draw on camera frame)"""
        instructions = [
            "Instructions:",
            "Toss gestures (hold steady):",
            "  - Rock = closed fist (0 fingers)",
            "  - Paper = open palm (5 fingers)",
            "  - Scissors = two fingers (2 fingers)",
            "Runs: 1-5 fingers or thumb up for 6",
            "Same gesture = OUT",
            "Press 'q' to quit, 'r' to restart"
        ]
        # Display instructions in Game Info only
        self.display_frame(frame, text=None, details=instructions)
        return frame

    def show_toss_result(self, frame, player_choice, computer_choice, winner):
        """Show toss result"""
        details = [
            "Toss Result:",
            f"Player: {player_choice}",
            f"Computer: {computer_choice}",
            f"Winner: {winner}"
        ]
        self.display_frame(frame, text=None, details=details)
        return frame

    def show_game_status(self, frame, status, player_score, computer_score):
        """Show current game status"""
        details = [
            f"Status: {status}",
            f"Player Score: {player_score}",
            f"Computer Score: {computer_score}"
        ]
        self.display_frame(frame, text=None, details=details)
        return frame

    def wait_for_key(self, delay=1):
        """Wait for a key press"""
        # If delay==0, poll in small intervals to keep GUI responsive and ensure keypresses
        if delay == 0:
            while True:
                key = cv2.waitKey(50) & 0xFF
                if key != 255:
                    return key
        return cv2.waitKey(delay) & 0xFF

    def close(self):
        try:
            cv2.destroyWindow('Game Screen')
        except cv2.error:
            pass
        try:
            cv2.destroyWindow('Game Info')
        except cv2.error:
            pass
        # Finally, destroy any remaining windows
        try:
            cv2.destroyAllWindows()
        except cv2.error:
            pass