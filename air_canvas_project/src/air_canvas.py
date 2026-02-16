#!/usr/bin/env python3
"""
Air Canvas - Hand Gesture-Based Virtual Drawing System
Compatible with MediaPipe 0.10.30+ (handles model download)
"""

import sys
import cv2
import numpy as np
from collections import deque
import time
import os
import urllib.request


def download_model():
    """Download MediaPipe hand landmark model if not present."""
    model_path = "hand_landmarker.task"
    
    if os.path.exists(model_path):
        print(f"✓ Model found: {model_path}")
        return model_path
    
    print("Downloading hand landmark model (first time only)...")
    model_url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
    
    try:
        urllib.request.urlretrieve(model_url, model_path)
        print(f"✓ Model downloaded: {model_path}")
        return model_path
    except Exception as e:
        print(f"✗ Failed to download model: {e}")
        print("\nPlease download manually:")
        print(f"  URL: {model_url}")
        print(f"  Save as: {model_path}")
        return None


def check_mediapipe():
    """Check MediaPipe and determine which API to use."""
    try:
        import mediapipe as mp
        print(f"MediaPipe version: {mp.__version__}")
        
        # Check for new API (tasks)
        if hasattr(mp, 'tasks'):
            print("✓ Using MediaPipe Tasks API (new)")
            return 'tasks', mp
        # Check for old API (solutions)
        elif hasattr(mp, 'solutions'):
            print("✓ Using MediaPipe Solutions API (legacy)")
            return 'solutions', mp
        else:
            print("✗ Unknown MediaPipe API structure")
            return None, None
    except ImportError:
        print("✗ MediaPipe not installed")
        print("Install with: pip install mediapipe")
        return None, None


# Check MediaPipe before proceeding
api_type, mp_module = check_mediapipe()
if api_type is None:
    print("\nExiting due to MediaPipe issues...")
    sys.exit(1)


class PositionSmoother:
    """Smooths position data using moving average filter."""
    
    def __init__(self, buffer_size=5):
        self.buffer = deque(maxlen=buffer_size)
    
    def smooth(self, point):
        self.buffer.append(point)
        avg_x = sum(p[0] for p in self.buffer) // len(self.buffer)
        avg_y = sum(p[1] for p in self.buffer) // len(self.buffer)
        return (avg_x, avg_y)
    
    def clear(self):
        self.buffer.clear()


class AirCanvas:
    """Main Air Canvas application."""
    
    def __init__(self, camera_id=0, frame_width=1280, frame_height=720):
        global api_type
        print("\nInitializing Air Canvas...")
        
        # Initialize MediaPipe based on API type
        if api_type == 'tasks':
            if not self._init_mediapipe_tasks():
                # Fall back to trying solutions API
                print("Falling back to legacy API...")
                api_type = 'solutions'
                self._init_mediapipe_solutions()
        else:
            self._init_mediapipe_solutions()
        
        # Initialize camera
        self.cap = cv2.VideoCapture(camera_id)
        if not self.cap.isOpened():
            raise RuntimeError(f"Camera {camera_id} failed to open")
        
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, frame_width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, frame_height)
        
        ret, frame = self.cap.read()
        if not ret:
            self.cap.release()
            raise RuntimeError("Failed to read from camera")
        
        self.frame_height, self.frame_width = frame.shape[:2]
        print(f"✓ Camera: {self.frame_width}x{self.frame_height}")
        
        # Initialize canvas
        self.canvas = np.zeros((self.frame_height, self.frame_width, 3), dtype=np.uint8)
        
        # Colors
        self.colors = [
            ((0, 0, 255), "Red"),
            ((0, 255, 0), "Green"),
            ((255, 0, 0), "Blue"),
            ((0, 255, 255), "Yellow"),
            ((255, 255, 255), "White"),
            ((255, 0, 255), "Magenta"),
            ((0, 165, 255), "Orange")
        ]
        
        # State
        self.prev_point = None
        self.current_color = self.colors[0][0]
        self.current_color_name = self.colors[0][1]
        self.brush_thickness = 5
        self.eraser_mode = False
        self.eraser_size = 30
        self.palette_height = 70
        self.show_landmarks = True
        self.clear_gesture_timer = 0
        self.clear_gesture_duration = 2.0
        self.smoother = PositionSmoother(buffer_size=5)
        self.fps = 0
        self.fps_time = time.time()
        self.frame_count = 0
        self.output_dir = "saved_drawings"
        os.makedirs(self.output_dir, exist_ok=True)
        
        print("✓ Air Canvas ready!\n")
    
    def _init_mediapipe_tasks(self):
        """Initialize MediaPipe with new Tasks API."""
        try:
            from mediapipe.tasks import python
            from mediapipe.tasks.python import vision
            
            # Download model if needed
            model_path = download_model()
            if model_path is None:
                print("✗ Cannot proceed without model file")
                return False
            
            # Create hand landmarker
            base_options = python.BaseOptions(model_asset_path=model_path)
            
            options = vision.HandLandmarkerOptions(
                base_options=base_options,
                num_hands=1,
                min_hand_detection_confidence=0.5,
                min_hand_presence_confidence=0.5,
                min_tracking_confidence=0.5
            )
            
            self.detector = vision.HandLandmarker.create_from_options(options)
            self.api_type = 'tasks'
            print("✓ MediaPipe Tasks API initialized")
            return True
        except Exception as e:
            print(f"✗ Tasks API initialization failed: {e}")
            return False
    
    def _init_mediapipe_solutions(self):
        """Initialize MediaPipe with legacy Solutions API."""
        try:
            self.mp_hands = mp_module.solutions.hands
            self.hands = self.mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=1,
                min_detection_confidence=0.7,
                min_tracking_confidence=0.5
            )
            self.mp_draw = mp_module.solutions.drawing_utils
            self.api_type = 'solutions'
            print("✓ MediaPipe Solutions API initialized")
            return True
        except Exception as e:
            print(f"✗ Solutions API initialization failed: {e}")
            raise
    
    def process_with_tasks(self, frame):
        """Process frame with new Tasks API."""
        from mediapipe import Image, ImageFormat
        mp_image = Image(image_format=ImageFormat.SRGB, data=frame)
        results = self.detector.detect(mp_image)
        
        if results.hand_landmarks:
            return results.hand_landmarks[0]
        return None
    
    def process_with_solutions(self, frame):
        """Process frame with legacy Solutions API."""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        if results.multi_hand_landmarks:
            return results.multi_hand_landmarks[0]
        return None
    
    def get_landmarks(self, frame):
        """Get hand landmarks using appropriate API."""
        if self.api_type == 'tasks':
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            return self.process_with_tasks(rgb_frame)
        else:
            return self.process_with_solutions(frame)
    
    def draw_landmarks_on_frame(self, frame, hand_landmarks):
        """Draw hand landmarks on frame."""
        if not self.show_landmarks:
            return
        
        h, w = frame.shape[:2]
        
        # Draw landmarks
        for i, landmark in enumerate(hand_landmarks if self.api_type == 'tasks' else hand_landmarks.landmark):
            x, y = int(landmark.x * w), int(landmark.y * h)
            cv2.circle(frame, (x, y), 3, (0, 255, 0), -1)
            if i in [4, 8, 12, 16, 20]:
                cv2.putText(frame, str(i), (x-10, y-10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.3, (255, 0, 0), 1)
        
        # Draw connections
        connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),
            (0, 5), (5, 6), (6, 7), (7, 8),
            (0, 9), (9, 10), (10, 11), (11, 12),
            (0, 13), (13, 14), (14, 15), (15, 16),
            (0, 17), (17, 18), (18, 19), (19, 20),
        ]
        
        landmarks_list = hand_landmarks if self.api_type == 'tasks' else hand_landmarks.landmark
        
        for start, end in connections:
            if start < len(landmarks_list) and end < len(landmarks_list):
                start_lm = landmarks_list[start]
                end_lm = landmarks_list[end]
                x1, y1 = int(start_lm.x * w), int(start_lm.y * h)
                x2, y2 = int(end_lm.x * w), int(end_lm.y * h)
                cv2.line(frame, (x1, y1), (x2, y2), (255, 0, 0), 1)
    
    def is_finger_extended(self, landmarks, tip_id, pip_id):
        """Check if finger is extended."""
        landmarks_list = landmarks if self.api_type == 'tasks' else landmarks.landmark
        return landmarks_list[tip_id].y < landmarks_list[pip_id].y
    
    def is_drawing_gesture(self, hand_landmarks):
        """One finger up."""
        index_up = self.is_finger_extended(hand_landmarks, 8, 6)
        middle_down = not self.is_finger_extended(hand_landmarks, 12, 10)
        ring_down = not self.is_finger_extended(hand_landmarks, 16, 14)
        pinky_down = not self.is_finger_extended(hand_landmarks, 20, 18)
        return index_up and middle_down and ring_down and pinky_down
    
    def is_selection_gesture(self, hand_landmarks):
        """Two fingers up."""
        index_up = self.is_finger_extended(hand_landmarks, 8, 6)
        middle_up = self.is_finger_extended(hand_landmarks, 12, 10)
        ring_down = not self.is_finger_extended(hand_landmarks, 16, 14)
        pinky_down = not self.is_finger_extended(hand_landmarks, 20, 18)
        return index_up and middle_up and ring_down and pinky_down
    
    def is_clear_gesture(self, hand_landmarks):
        """All fingers up."""
        fingers = [8, 12, 16, 20]
        finger_bases = [6, 10, 14, 18]
        return all(self.is_finger_extended(hand_landmarks, tip, base)
                  for tip, base in zip(fingers, finger_bases))
    
    def is_eraser_gesture(self, hand_landmarks):
        """Fist."""
        fingers = [8, 12, 16, 20]
        finger_bases = [6, 10, 14, 18]
        all_folded = all(not self.is_finger_extended(hand_landmarks, tip, base)
                        for tip, base in zip(fingers, finger_bases))
        
        landmarks_list = hand_landmarks if self.api_type == 'tasks' else hand_landmarks.landmark
        thumb_folded = landmarks_list[4].x < landmarks_list[3].x
        return all_folded and thumb_folded
    
    def get_finger_position(self, hand_landmarks, finger_id=8):
        """Get finger position."""
        landmarks_list = hand_landmarks if self.api_type == 'tasks' else hand_landmarks.landmark
        landmark = landmarks_list[finger_id]
        x = int(landmark.x * self.frame_width)
        y = int(landmark.y * self.frame_height)
        return x, y
    
    def get_color_from_position(self, x):
        """Get color from palette position."""
        zone_width = self.frame_width // len(self.colors)
        color_index = min(x // zone_width, len(self.colors) - 1)
        return self.colors[color_index]
    
    def draw_color_palette(self, frame):
        """Draw color palette."""
        zone_width = self.frame_width // len(self.colors)
        for i, (color, name) in enumerate(self.colors):
            x1, x2 = i * zone_width, (i + 1) * zone_width
            cv2.rectangle(frame, (x1, 0), (x2, self.palette_height), color, -1)
            border = (255, 255, 255) if color != (255, 255, 255) else (0, 0, 0)
            cv2.rectangle(frame, (x1, 0), (x2, self.palette_height), border, 2)
            if color == self.current_color:
                cv2.rectangle(frame, (x1+5, 5), (x2-5, self.palette_height-5), (255,255,255), 3)
            text_color = (255,255,255) if sum(color) < 400 else (0,0,0)
            cv2.putText(frame, name, (x1+10, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.5, text_color, 1)
    
    def draw_ui_info(self, frame):
        """Draw UI info."""
        cv2.rectangle(frame, (10, self.frame_height-180), (400, self.frame_height-10), (0,0,0), -1)
        cv2.rectangle(frame, (10, self.frame_height-180), (400, self.frame_height-10), (255,255,255), 2)
        
        instructions = [
            "Controls:", "1 finger: DRAW", "2 fingers: SELECT",
            "Fist: ERASER", "Open palm (2s): CLEAR",
            f"Color: {self.current_color_name}",
            f"Mode: {'ERASER' if self.eraser_mode else 'DRAW'}",
            "'s'=Save | 'q'=Quit"
        ]
        
        y_offset = self.frame_height - 160
        for i, text in enumerate(instructions):
            color = (0,255,0) if i == 0 else (255,255,255)
            scale = 0.5 if i == 0 else 0.4
            cv2.putText(frame, text, (20, y_offset + i*20), cv2.FONT_HERSHEY_SIMPLEX, scale, color, 1)
        
        cv2.putText(frame, f"FPS: {self.fps:.1f}", (self.frame_width-100, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)
        
        if self.clear_gesture_timer > 0:
            progress = self.clear_gesture_timer / self.clear_gesture_duration
            bar_width = int(300 * progress)
            bar_x, bar_y = (self.frame_width - 300) // 2, 100
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x+300, bar_y+30), (50,50,50), -1)
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x+bar_width, bar_y+30), (0,255,0), -1)
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x+300, bar_y+30), (255,255,255), 2)
            cv2.putText(frame, "Hold to clear...", (bar_x+30, bar_y+20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)
    
    def calculate_fps(self):
        """Calculate FPS."""
        self.frame_count += 1
        current_time = time.time()
        if current_time - self.fps_time >= 1.0:
            self.fps = self.frame_count / (current_time - self.fps_time)
            self.frame_count = 0
            self.fps_time = current_time
    
    def save_drawing(self):
        """Save drawing."""
        filename = f"{self.output_dir}/drawing_{time.strftime('%Y%m%d_%H%M%S')}.png"
        cv2.imwrite(filename, self.canvas)
        print(f"Saved: {filename}")
        return filename
    
    def process_frame(self, frame, hand_landmarks):
        """Process frame with gestures."""
        x, y = self.get_finger_position(hand_landmarks, 8)
        x, y = self.smoother.smooth((x, y))
        curr_point = (x, y)
        
        if self.is_clear_gesture(hand_landmarks):
            if self.clear_gesture_timer == 0:
                self.clear_gesture_start = time.time()
                self.clear_gesture_timer = 0.1
            else:
                self.clear_gesture_timer = time.time() - self.clear_gesture_start
                if self.clear_gesture_timer >= self.clear_gesture_duration:
                    self.canvas = np.zeros_like(self.canvas)
                    self.prev_point = None
                    self.clear_gesture_timer = 0
        else:
            self.clear_gesture_timer = 0
        
        if self.is_eraser_gesture(hand_landmarks):
            self.eraser_mode = True
            cv2.circle(frame, curr_point, self.eraser_size, (0,0,0), 2)
            cv2.circle(frame, curr_point, self.eraser_size, (255,255,255), 1)
            cv2.circle(self.canvas, curr_point, self.eraser_size, (0,0,0), -1)
            self.prev_point = None
        elif self.is_selection_gesture(hand_landmarks):
            self.eraser_mode = False
            cv2.circle(frame, curr_point, 15, (0,255,255), 2)
            if y < self.palette_height:
                self.current_color, self.current_color_name = self.get_color_from_position(x)
            self.prev_point = None
        elif self.is_drawing_gesture(hand_landmarks):
            self.eraser_mode = False
            cv2.circle(frame, curr_point, self.brush_thickness+5, self.current_color, 2)
            if y > self.palette_height:
                if self.prev_point:
                    cv2.line(self.canvas, self.prev_point, curr_point, self.current_color, self.brush_thickness)
                self.prev_point = curr_point
            else:
                self.prev_point = None
        else:
            self.prev_point = None
    
    def run(self):
        """Main loop."""
        print("="*60)
        print("AIR CANVAS")
        print("="*60)
        print("\n☝️  1 finger: DRAW")
        print("✌️  2 fingers: SELECT")
        print("✊  Fist: ERASE")
        print("🖐️  Palm (2s): CLEAR\n")
        print("'s'=Save | 'l'=Landmarks | 'q'=Quit")
        print("="*60 + "\n")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            hand_landmarks = self.get_landmarks(frame)
            
            self.draw_color_palette(frame)
            
            if hand_landmarks:
                self.draw_landmarks_on_frame(frame, hand_landmarks)
                self.process_frame(frame, hand_landmarks)
            else:
                self.prev_point = None
                self.smoother.clear()
            
            self.draw_ui_info(frame)
            output = cv2.addWeighted(frame, 0.4, self.canvas, 0.6, 0)
            self.calculate_fps()
            
            cv2.imshow('Air Canvas - Press Q to Quit', output)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                self.save_drawing()
            elif key == ord('l'):
                self.show_landmarks = not self.show_landmarks
            elif key in [ord('+'), ord('=')]:
                self.brush_thickness = min(self.brush_thickness + 2, 20)
            elif key in [ord('-'), ord('_')]:
                self.brush_thickness = max(self.brush_thickness - 2, 2)
        
        self.cleanup()
    
    def cleanup(self):
        """Cleanup."""
        self.cap.release()
        cv2.destroyAllWindows()
        print("\nGoodbye!")


def main():
    """Main entry."""
    try:
        app = AirCanvas(camera_id=0, frame_width=1280, frame_height=720)
        app.run()
    except KeyboardInterrupt:
        print("\n\nInterrupted")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
