import cv2
import sys
import time
import logging
import signal
from typing import Optional
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config.settings import *
from src.hand_tracker import HandTracker, HandLandmarkIndices
from src.gesture_recognizer import GestureRecognizer
from src.volume_controller import VolumeController
from src.utils import draw_volume_bar, draw_landmarks_with_circles, setup_logging

logger = logging.getLogger(__name__)

class VirtualVolumeController:
    def __init__(self):
        setup_logging(str(LOG_FILE), LOG_LEVEL)
        logger.info("=" * 50)
        logger.info("Virtual Volume Controller Starting...")
        logger.info("=" * 50)
        
        self.hand_tracker = HandTracker()
        self.gesture_recognizer = GestureRecognizer()
        self.volume_controller = VolumeController()
        
        self.cap = None
        self.frame_count = 0
        self.fps = 0
        self.last_fps_time = time.time()
        
        self.running = False
        self._cleaned_up = False
        self.volume_percent = int(self.volume_controller.get_volume() * 100)
        self.current_volume = 0.0
        
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        logger.info("Application initialized successfully")
    
    def signal_handler(self, sig, frame):
        # Just stop the loop; run()'s finally block performs cleanup once.
        logger.info("Received shutdown signal")
        self.running = False
    
    def initialize_camera(self) -> bool:
        try:
            self.cap = cv2.VideoCapture(CAMERA_INDEX)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
            self.cap.set(cv2.CAP_PROP_FPS, CAMERA_FPS)
            
            if not self.cap.isOpened():
                logger.error("Failed to open webcam")
                return False
            
            logger.info(f"Camera initialized: {CAMERA_WIDTH}x{CAMERA_HEIGHT} @ {CAMERA_FPS}FPS")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize camera: {e}")
            return False
    
    def process_frame(self, frame: np.ndarray) -> np.ndarray:
        frame = cv2.flip(frame, 1)
        processed_frame, landmarks = self.hand_tracker.process_frame(frame)
        
        if landmarks and len(landmarks) > HandLandmarkIndices.INDEX_TIP:
            thumb_tip = landmarks[HandLandmarkIndices.THUMB_TIP]
            index_tip = landmarks[HandLandmarkIndices.INDEX_TIP]
            
            draw_landmarks_with_circles(processed_frame, landmarks, HandLandmarkIndices.THUMB_TIP, HandLandmarkIndices.INDEX_TIP)
            
            # Compute once per frame so smoothing advances once and the bar matches the volume set
            gesture_info = self.gesture_recognizer.get_gesture_info(thumb_tip, index_tip)
            volume = gesture_info["volume_normalized"]
            self.volume_controller.set_volume(volume)
            
            self.current_volume = volume
            self.volume_percent = int(volume * 100)
            
            cv2.putText(processed_frame, f'Distance: {gesture_info["distance_pixels"]}px', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        draw_volume_bar(processed_frame, self.volume_percent, UI_VOLUME_BAR_X, UI_VOLUME_BAR_Y, UI_VOLUME_BAR_WIDTH, UI_VOLUME_BAR_HEIGHT)
        
        self.update_fps()
        cv2.putText(processed_frame, f'FPS: {self.fps:.1f}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        self.display_instructions(processed_frame)
        
        return processed_frame
    
    def display_instructions(self, frame: np.ndarray):
        instructions = ['Virtual Volume Controller', 'Pinch thumb & index to control volume', 'Move apart to increase', 'Move together to decrease', '"M" mute, "F" fullscreen, "q"/ESC quit']
        y_pos = frame.shape[0] - 30
        for i, instruction in enumerate(instructions):
            cv2.putText(frame, instruction, (10, y_pos - i * 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    
    def update_fps(self):
        self.frame_count += 1
        current_time = time.time()
        if current_time - self.last_fps_time >= 1.0:
            self.fps = self.frame_count
            self.frame_count = 0
            self.last_fps_time = current_time
    
    def run(self):
        if not self.initialize_camera():
            logger.error("Failed to initialize camera. Exiting.")
            return
        
        self.running = True
        logger.info("Application running. Press 'q' to quit.")

        # Resizable window (keeps aspect ratio); F toggles fullscreen
        cv2.namedWindow(UI_WINDOW_NAME, cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
        cv2.resizeWindow(UI_WINDOW_NAME, 1280, 720)
        fullscreen = False
        
        try:
            while self.running:
                ret, frame = self.cap.read()
                if not ret:
                    logger.warning("Failed to capture frame")
                    time.sleep(0.05)
                    continue
                
                processed_frame = self.process_frame(frame)
                cv2.imshow(UI_WINDOW_NAME, processed_frame)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == 27:
                    logger.info("Quit key pressed")
                    break
                
                if key == ord('f'):
                    fullscreen = not fullscreen
                    cv2.setWindowProperty(
                        UI_WINDOW_NAME, cv2.WND_PROP_FULLSCREEN,
                        cv2.WINDOW_FULLSCREEN if fullscreen else cv2.WINDOW_NORMAL)

                # Closing the window with the X button also quits
                if cv2.getWindowProperty(UI_WINDOW_NAME, cv2.WND_PROP_VISIBLE) < 1:
                    break

                if key == ord('m'):
                    self.volume_controller.mute(not self.volume_controller.is_muted())
                    logger.info(f"Mute toggled: {self.volume_controller.is_muted()}")
                
        except KeyboardInterrupt:
            logger.info("Keyboard interrupt received")
        except Exception as e:
            logger.error(f"Error in main loop: {e}")
        finally:
            self.cleanup()
    
    def cleanup(self):
        if self._cleaned_up:
            return
        self._cleaned_up = True
        logger.info("Cleaning up resources...")
        if self.cap:
            self.cap.release()
            logger.info("Camera released")
        self.hand_tracker.release()
        cv2.destroyAllWindows()
        logger.info("Application closed successfully")
        logger.info("=" * 50)

def main():
    app = VirtualVolumeController()
    app.run()

if __name__ == '__main__':
    main()
