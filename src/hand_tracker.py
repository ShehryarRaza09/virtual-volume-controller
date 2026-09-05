import cv2
import mediapipe as mp
import numpy as np
from typing import List, Tuple, Optional
import logging
from config.settings import *

logger = logging.getLogger(__name__)

class HandTracker:
    def __init__(self, max_hands: int = MP_MAX_HANDS, detection_confidence: float = MP_HAND_DETECTION_CONFIDENCE, tracking_confidence: float = MP_HAND_TRACKING_CONFIDENCE):
        self.max_hands = max_hands
        self.detection_confidence = detection_confidence
        self.tracking_confidence = tracking_confidence
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        self.hands = self.mp_hands.Hands(
            max_num_hands=self.max_hands,
            min_detection_confidence=self.detection_confidence,
            min_tracking_confidence=self.tracking_confidence
        )
        logger.info("HandTracker initialized successfully")
    
    def detect_hands(self, frame: np.ndarray) -> np.ndarray:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb_frame.flags.writeable = False
        self.results = self.hands.process(rgb_frame)
        rgb_frame.flags.writeable = True
        return cv2.cvtColor(rgb_frame, cv2.COLOR_RGB2BGR)
    
    def draw_landmarks(self, frame: np.ndarray) -> np.ndarray:
        if self.results.multi_hand_landmarks:
            for hand_landmarks in self.results.multi_hand_landmarks:
                self.mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing_styles.get_default_hand_landmarks_style(),
                    self.mp_drawing_styles.get_default_hand_connections_style()
                )
        return frame
    
    def get_landmarks(self) -> Optional[List[Tuple[int, int]]]:
        if not self.results.multi_hand_landmarks:
            return None
        landmarks = []
        h, w, _ = self.frame_shape if hasattr(self, 'frame_shape') else (480, 640, 3)
        for hand_landmarks in self.results.multi_hand_landmarks:
            for lm in hand_landmarks.landmark:
                cx, cy = int(lm.x * w), int(lm.y * h)
                landmarks.append((cx, cy))
            break
        return landmarks
    
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Optional[List[Tuple[int, int]]]]:
        self.frame_shape = frame.shape
        processed_frame = self.detect_hands(frame)
        processed_frame = self.draw_landmarks(processed_frame)
        landmarks = self.get_landmarks()
        return processed_frame, landmarks
    
    def release(self):
        self.hands.close()
        logger.info("HandTracker resources released")

class HandLandmarkIndices:
    WRIST = 0
    THUMB_CMC = 1
    THUMB_MCP = 2
    THUMB_IP = 3
    THUMB_TIP = 4
    INDEX_MCP = 5
    INDEX_PIP = 6
    INDEX_DIP = 7
    INDEX_TIP = 8
    MIDDLE_MCP = 9
    MIDDLE_PIP = 10
    MIDDLE_DIP = 11
    MIDDLE_TIP = 12
    RING_MCP = 13
    RING_PIP = 14
    RING_DIP = 15
    RING_TIP = 16
    PINKY_MCP = 17
    PINKY_PIP = 18
    PINKY_DIP = 19
    PINKY_TIP = 20
