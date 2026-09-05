import math
import cv2
import numpy as np
from typing import Tuple, List
import logging

logger = logging.getLogger(__name__)

def calculate_distance(point1: Tuple[int, int], point2: Tuple[int, int]) -> float:
    return math.hypot(point2[0] - point1[0], point2[1] - point1[1])

def map_value(value: float, in_min: float, in_max: float, out_min: float, out_max: float) -> float:
    return ((value - in_min) / (in_max - in_min)) * (out_max - out_min) + out_min

def clamp(value: float, min_val: float, max_val: float) -> float:
    return max(min_val, min(max_val, value))

def draw_volume_bar(frame: np.ndarray, volume_percent: float, x: int = 50, y: int = 150, width: int = 35, height: int = 300) -> None:
    cv2.rectangle(frame, (x, y), (x + width, y + height), (255, 255, 255), 3)
    bar_height = int((volume_percent / 100) * height)
    cv2.rectangle(frame, (x, y + height - bar_height), (x + width, y + height), (0, 255, 0), cv2.FILLED)
    cv2.putText(frame, f'{int(volume_percent)}%', (x - 10, y + height + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

def draw_landmarks_with_circles(frame: np.ndarray, landmarks: List[Tuple[int, int]], index1: int, index2: int) -> None:
    if len(landmarks) > max(index1, index2):
        point1 = landmarks[index1]
        point2 = landmarks[index2]
        cv2.circle(frame, point1, 10, (255, 0, 255), cv2.FILLED)
        cv2.circle(frame, point2, 10, (255, 0, 255), cv2.FILLED)
        cv2.line(frame, point1, point2, (255, 0, 255), 3)

def setup_logging(log_file: str = 'app.log', level: str = 'INFO') -> None:
    import logging
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[logging.FileHandler(log_file), logging.StreamHandler()]
    )
