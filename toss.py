import cv2
import numpy as np
import time
from gesture_recognition import GestureRecognizer
from gui import GameGUI
from utils import get_random_choice
from config import COMPUTER_CHOICES

class TossManager:
    def __init__(self, camera_index=0):
        self.gesture_recognizer = GestureRecognizer()
        self.gui = GameGUI()
        self.cap = cv2.VideoCapture(camera_index)
        self.camera_available = self.cap.isOpened()
        if not self.camera_available:
            print("Warning: Camera not available. Game will not function properly.")

    def perform_toss(self):
        """Perform the toss and return the winner and their choice"""
        if not self.camera_available:
            print("Camera not available. Simulating toss with GUI...")
            computer_gesture = get_random_choice(['rock', 'paper', 'scissors'])
            player_gesture = get_random_choice(['rock', 'paper', 'scissors'])  # Simulate player
            winner = self.determine_winner(player_gesture, computer_gesture)
            choice = self.get_winner_choice(winner)

            # Create dummy frame for GUI
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            # Only show overlays in GUI info window
            self.gui.display_frame(frame, text=None, details=[f"Simulated Toss: {winner} wins and chooses to {choice}", f"Player: {player_gesture}", f"Computer: {computer_gesture}", f"Winner: {winner}"])
            print(f"Press 'q' in the OpenCV window to continue...")
            while True:
                key = self.gui.wait_for_key(1)
                if key == ord('q'):
                    break
            return winner, choice

        print("Starting toss... Show your gesture!")

        timeout_seconds = 8
        while True:
            # Each toss attempt: computer picks and we wait for player gesture
            computer_gesture = get_random_choice(['rock', 'paper', 'scissors'])
            player_gesture = None
            start_time = time.time()

            # Wait for a valid player gesture or timeout. Require stability (consecutive frames) to accept.
            stable_gesture = None
            stable_count = 0
            required_stable = 3
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    return None, None

                frame, detected_gesture = self.gesture_recognizer.process_frame(frame, 'toss')

                # Update stability counters
                if detected_gesture:
                    if stable_gesture == detected_gesture:
                        stable_count += 1
                    else:
                        stable_gesture = detected_gesture
                        stable_count = 1
                else:
                    stable_gesture = None
                    stable_count = 0

                # Build info lines with clear mapping and hold countdown
                mapping_lines = [
                    "Toss gestures:",
                    "Rock = closed fist (0 fingers)",
                    "Paper = open palm (5 fingers)",
                    "Scissors = two fingers (2 fingers)",
                ]

                if detected_gesture:
                    mapping_lines.append(f"Detected: {detected_gesture}  Hold steady: {stable_count}/{required_stable}")
                else:
                    mapping_lines.append("Show your toss gesture now")

                mapping_lines.append("Press 'q' to quit.")
                # Only show info in Game Info window
                self.gui.display_frame(frame, text=None, details=mapping_lines)

                # Accept when stable for required_stable frames
                if detected_gesture and stable_count >= required_stable:
                    player_gesture = detected_gesture
                    # small confirmation pause
                    self.gui.display_frame(frame, text=None, details=[f"Gesture {player_gesture} confirmed."])
                    cv2.waitKey(500)
                    break

                key = self.gui.wait_for_key(1)
                if key == ord('q'):
                    return None, None

                # If timeout, prompt for retry or quit
                if time.time() - start_time > timeout_seconds:
                    self.gui.display_frame(frame, text=None, details=["No toss gesture detected.", "Press 'r' to retry or 'q' to quit."])
                    key2 = self.gui.wait_for_key(0)
                    if key2 == ord('q'):
                        return None, None
                    elif key2 == ord('r'):
                        # restart outer toss attempt
                        break
                    else:
                        # continue waiting if other key
                        start_time = time.time()
                        continue

            # If player didn't show gesture and user chose retry, restart
            if player_gesture is None:
                continue

            # Determine winner
            winner = self.determine_winner(player_gesture, computer_gesture)
            if winner == "Tie":
                # Show tie and allow retry or quit
                ret, frame = self.cap.read()
                if not ret:
                    return None, None
                self.gui.display_frame(frame, text=None, details=["Toss Tie! Show gestures again.", "Press 'r' to retry toss or 'q' to quit."])
                key = self.gui.wait_for_key(0)
                if key == ord('q'):
                    return None, None
                else:
                    # restart outer loop for retry
                    continue

            # Winner found and not tie -> handle choice
            if winner == "Player":
                ret, frame = self.cap.read()
                if not ret:
                    return None, None
                self.gui.display_frame(
                    frame,
                    text=None,
                    details=[
                        f"Toss Result:",
                        f"Player: {player_gesture}",
                        f"Computer: {computer_gesture}",
                        f"Winner: {winner}",
                        "You won the toss! Press 'b' to Bat or 'l' to Bowl."
                    ]
                )
                choice = None
                while True:
                    key = self.gui.wait_for_key(0)
                    if key == ord('b'):
                        choice = "bat"
                        break
                    elif key == ord('l'):
                        choice = "bowl"
                        break
                    elif key == ord('q'):
                        return None, None

                # Show final choice
                self.gui.display_frame(frame, text=None, details=[f"You chose to {choice.upper()}!"])
                cv2.waitKey(1500)
                return winner, choice
            else:
                choice = self.get_winner_choice(winner)
                ret, frame = self.cap.read()
                if not ret:
                    return None, None
                self.gui.display_frame(
                    frame,
                    text=None,
                    details=[
                        f"Toss Result:",
                        f"Player: {player_gesture}",
                        f"Computer: {computer_gesture}",
                        f"Winner: {winner}",
                        f"Computer chose to {choice.upper()}!"
                    ]
                )
                cv2.waitKey(2000)
                return winner, choice

    def determine_winner(self, player, computer):
        """Determine the winner of the toss"""
        if player == computer:
            return "Tie"  # Handle tie by replaying or random
        elif (player == 'rock' and computer == 'scissors') or \
             (player == 'paper' and computer == 'rock') or \
             (player == 'scissors' and computer == 'paper'):
            return "Player"
        else:
            return "Computer"

    def get_winner_choice(self, winner):
        """Get the choice (bat or bowl) from the winner"""
        if winner == "Computer":
            return get_random_choice(COMPUTER_CHOICES)
        elif winner == "Player":
            # For simplicity, assume player chooses bat. In full implementation, add input
            return "bat"
        else:
            return get_random_choice(COMPUTER_CHOICES)

    def release_camera(self):
        """Release the camera"""
        self.cap.release()
        self.gui.close()
