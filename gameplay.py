import cv2
import numpy as np
from gesture_recognition import GestureRecognizer
from gui import GameGUI
from utils import is_out

class GameplayManager:
    def __init__(self, camera_index=0):
        self.gesture_recognizer = GestureRecognizer()
        self.cap = cv2.VideoCapture(camera_index)
        self.camera_available = self.cap.isOpened()
        if not self.camera_available:
            print("Warning: Camera not available for gameplay.")
        self.player_score = 0
        self.computer_score = 0
        self.is_player_batting = True
        self._fallback_gui = None

    def _get_gui(self, gui):
        """Return the provided gui or a cached fallback GUI instance."""
        if gui is not None:
            return gui
        if self._fallback_gui is None:
            self._fallback_gui = GameGUI()
        return self._fallback_gui

    def play_innings(self, gui=None, batting=True, target=None):
        """Play one innings of batting or bowling

        If target is provided (int), the innings will end early when the batting side
        reaches or exceeds the target (chase). Returns (player_score, computer_score).
        """
        self.is_player_batting = batting
        self.player_score = 0
        self.computer_score = 0

        gui = self._get_gui(gui)
        if not self.camera_available:
            print("Camera not available. Simulating gameplay with GUI...")
            # Simulate a short game
            for _ in range(5):
                player_gesture = self.get_computer_gesture()  # Simulate player
                computer_gesture = self.get_computer_gesture()
                if is_out(player_gesture, computer_gesture):
                    print("OUT!")
                    frame = np.zeros((480, 640, 3), dtype=np.uint8)
                    gui.display_frame(frame, text="OUT!", details=[f"Player Score: {self.player_score}" if batting else f"Computer Score: {self.computer_score}"])
                    cv2.waitKey(2000)
                    break
                else:
                    if batting:
                        self.player_score += player_gesture
                    else:
                        self.computer_score += computer_gesture
                    # Check chase target in simulation
                    if target is not None:
                        if batting and self.player_score >= target:
                            # batting side reached target -> innings end
                            frame = np.zeros((480, 640, 3), dtype=np.uint8)
                            gui.display_frame(frame, text=None, details=["Target reached! Innings over.", f"Player Score: {self.player_score}", f"Computer Score: {self.computer_score}"])
                            cv2.waitKey(1200)
                            return self.player_score, self.computer_score
                        if (not batting) and self.computer_score >= target:
                            frame = np.zeros((480, 640, 3), dtype=np.uint8)
                            gui.display_frame(frame, text=None, details=["Target reached! Innings over.", f"Player Score: {self.player_score}", f"Computer Score: {self.computer_score}"])
                            cv2.waitKey(1200)
                            return self.player_score, self.computer_score
                    print(f"Player: {self.player_score}  Computer: {self.computer_score}")
                    frame = np.zeros((480, 640, 3), dtype=np.uint8)
                    status = f"Player: {self.player_score}  Computer: {self.computer_score}"
                    gui.display_frame(frame, text=None, details=[status])
                    cv2.waitKey(1000)
            # Final score display
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            final_status = f"Final Score - Player: {self.player_score}  Computer: {self.computer_score}"
            gui.display_frame(frame, text=None, details=[final_status])
            print("Press 'q' in the OpenCV window to continue...")
            while True:
                key = gui.wait_for_key(1)
                if key == ord('q'):
                    break
            return self.player_score, self.computer_score

        last_gesture = None
        # accept_ready becomes True when there's no hand detected (player removed hand)
        accept_ready = True
        # stability window: require gesture to be seen for N consecutive frames before accepting
        stable_gesture = None
        stable_count = 0
        required_stable = 3

        while True:
            ret, frame = self.cap.read()
            if not ret:
                break

            frame, player_gesture = self.gesture_recognizer.process_frame(frame, 'runs')
            computer_gesture = self.get_computer_gesture()

            # If no hand detected, show prompt and current scores, mark ready to accept next gesture
            if player_gesture is None:
                gui.display_frame(frame, text=None, details=[
                    f"Player Score: {self.player_score}",
                    f"Computer Score: {self.computer_score}",
                    "Show your run gesture (1-6 fingers or thumb up)"
                ])
                accept_ready = True
                # reset stability tracker when hand is removed
                stable_gesture = None
                stable_count = 0
                if gui.wait_for_key(1) == ord('q'):
                    break
                continue

            # Update stability tracker
            if stable_gesture == player_gesture:
                stable_count += 1
            else:
                stable_gesture = player_gesture
                stable_count = 1

            # Only accept a new gesture when the system is ready (hand was removed since last accepted gesture)
            # and the gesture has been stable for required_stable frames
            if accept_ready and player_gesture > 0 and stable_count >= required_stable:
                accept_ready = False
                last_gesture = player_gesture
                # Computer chooses automatically
                computer_gesture = self.get_computer_gesture()

                # Check if OUT first, before adding any runs
                if is_out(player_gesture, computer_gesture):
                    # Show choices and scores for OUT event
                    gui.display_frame(frame, text="OUT!", details=[
                        f"Player Runs: {player_gesture} | Computer Runs: {computer_gesture}",
                        f"",
                        f"Player Total Score: {self.player_score}",
                        f"Computer Total Score: {self.computer_score}"
                    ])
                    cv2.waitKey(1200)
                    # Break the loop immediately when OUT occurs
                    break
                else:
                    # Add runs first
                    if batting:
                        self.player_score += player_gesture
                    else:
                        self.computer_score += computer_gesture
                    # Show choices and updated scores
                    gui.display_frame(frame, text="Ball Result", details=[
                        f"Player Runs: {player_gesture} | Computer Runs: {computer_gesture}",
                        f"",
                        f"Player Total Score: {self.player_score}",
                        f"Computer Total Score: {self.computer_score}"
                    ])
                    cv2.waitKey(800)

                    # After adding runs, check chase target: end innings immediately if achieved
                    if target is not None:
                        if batting and self.player_score >= target:
                            # batting side chased the target
                            gui.display_frame(frame, text="Target Reached!", details=[f"Player Total Score: {self.player_score}", f"Computer Total Score: {self.computer_score}", "", "Innings Over!"])
                            cv2.waitKey(1200)
                            return self.player_score, self.computer_score
                        if (not batting) and self.computer_score >= target:
                            gui.display_frame(frame, text="Target Reached!", details=[f"Player Total Score: {self.player_score}", f"Computer Total Score: {self.computer_score}", "", "Innings Over!"])
                            cv2.waitKey(1200)
                            return self.player_score, self.computer_score

                    # After processing show the live score
                    gui.display_frame(frame, text="Live Score", details=[f"Player Total Score: {self.player_score}", f"Computer Total Score: {self.computer_score}", "", "Show your run gesture..."])
                    if gui.wait_for_key(1) == ord('q'):
                        break

        return self.player_score, self.computer_score

    def get_computer_gesture(self):
        """Simulate computer gesture for runs"""
        import random
        return random.randint(1, 6)

    def release_camera(self):
        """Release the camera"""
        self.cap.release()
        # close fallback GUI if created
        try:
            if self._fallback_gui is not None:
                self._fallback_gui.close()
        except Exception:
            pass
        cv2.destroyAllWindows()
