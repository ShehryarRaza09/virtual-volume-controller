import numpy as np
from typing import Tuple, Optional
import logging
from config.settings import *
from src.utils import calculate_distance, map_value, clamp

logger = logging.getLogger(__name__)

class GestureRecognizer:
    def __init__(self, min_distance: float = MIN_DISTANCE, max_distance: float = MAX_DISTANCE, smoothing_factor: float = SMOOTHING_FACTOR):
        self.min_distance = min_distance
        self.max_distance = max_distance
        self.smoothing_factor = smoothing_factor
        self.smooth_volume = None
        self.previous_distance = 0.0
        logger.info(f"GestureRecognizer initialized with min_dist={min_distance}, max_dist={max_distance}, smoothing={smoothing_factor}")
    
    def calculate_volume_from_gesture(self, thumb_tip: Tuple[int, int], index_tip: Tuple[int, int]) -> float:
        distance = calculate_distance(thumb_tip, index_tip)
        self.previous_distance = distance
        if distance <= self.min_distance:
            volume = 0.0
        elif distance >= self.max_distance:
            volume = 1.0
        else:
            volume = (distance - self.min_distance) / (self.max_distance - self.min_distance)
        volume = clamp(volume, 0.0, 1.0)
        if ENABLE_SMOOTHING:
            if self.smooth_volume is None:
                # Start from the first measurement instead of 0 so the volume
                # doesn't dip to silence when a hand first appears.
                self.smooth_volume = volume
            else:
                self.smooth_volume = self.smooth_volume * (1 - self.smoothing_factor) + volume * self.smoothing_factor
            volume = self.smooth_volume
        return volume
    
    def get_gesture_info(self, thumb_tip: Tuple[int, int], index_tip: Tuple[int, int]) -> dict:
        """Compute the volume for this frame (advances smoothing once) plus details."""
        volume = self.calculate_volume_from_gesture(thumb_tip, index_tip)
        distance = self.previous_distance
        return {
            'distance': distance,
            'distance_pixels': int(distance),
            'volume_normalized': volume,
            'volume_percent': int(volume * 100),
            'thumb_position': thumb_tip,
            'index_position': index_tip,
            'is_muted': volume == 0.0,
            'is_max': volume == 1.0
        }
    
    def reset_smoothing(self):
        self.smooth_volume = None
        logger.debug("Smoothing reset")
    
    def update_parameters(self, min_distance: float = None, max_distance: float = None, smoothing_factor: float = None):
        if min_distance is not None:
            self.min_distance = min_distance
        if max_distance is not None:
            self.max_distance = max_distance
        if smoothing_factor is not None:
            self.smoothing_factor = clamp(smoothing_factor, 0.0, 1.0)
        logger.info(f"Parameters updated: min={self.min_distance}, max={self.max_distance}, smoothing={self.smoothing_factor}")

class GestureTypes:
    VOLUME_UP = 'volume_up'
    VOLUME_DOWN = 'volume_down'
    MUTE = 'mute'
    MAX_VOLUME = 'max_volume'
    PINCH = 'pinch'
    OPEN_HAND = 'open_hand'
    PEACE = 'peace'
    NONE = 'none'
