import cv2
import mediapipe as mp
import numpy as np
from config import GESTURES_TOSS, GESTURES_RUNS

class GestureRecognizer:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils

    def detect_hand(self, frame):
        """Detect hand landmarks in the frame"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        return results

    def get_finger_count(self, landmarks):
        """Count the number of fingers raised"""
        if not landmarks:
            return 0

        # Finger tip landmarks
        finger_tips = [8, 12, 16, 20]  # Index, Middle, Ring, Pinky
        thumb_tip = 4

        # Finger base landmarks
        finger_bases = [6, 10, 14, 18]
        thumb_base = 2

        count = 0

        # Check thumb
        if landmarks[thumb_tip].x > landmarks[thumb_base].x:
            count += 1

        # Check other fingers
        for tip, base in zip(finger_tips, finger_bases):
            if landmarks[tip].y < landmarks[base].y:
                count += 1

        return count

    def recognize_toss_gesture(self, landmarks):
        """Recognize Rock-Paper-Scissors gesture"""
        if not landmarks:
            return None

        finger_count = self.get_finger_count(landmarks)

        if finger_count == 0:
            return 'rock'
        elif finger_count == 5:
            return 'paper'
        elif finger_count == 2:
            return 'scissors'
        else:
            return None

    def recognize_runs_gesture(self, landmarks):
        """Recognize runs gesture (1-6 fingers or thumb up)"""
        if not landmarks:
            return None

        finger_count = self.get_finger_count(landmarks)

        if finger_count in [1, 2, 3, 4, 5]:
            return finger_count
        elif finger_count == 0:  # Thumb up scenario
            return 6
        else:
            return None

    def draw_landmarks(self, frame, results):
        """Draw hand landmarks on the frame"""
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(
                    frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS
                )
        return frame

    def process_frame(self, frame, gesture_type='runs'):
        """Process a frame and return gesture recognition result"""
        results = self.detect_hand(frame)
        frame = self.draw_landmarks(frame, results)

        if results.multi_hand_landmarks:
            landmarks = results.multi_hand_landmarks[0].landmark

            if gesture_type == 'toss':
                gesture = self.recognize_toss_gesture(landmarks)
            else:
                gesture = self.recognize_runs_gesture(landmarks)

            return frame, gesture
        else:
            return frame, None
