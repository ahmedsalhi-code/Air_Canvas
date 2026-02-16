#!/usr/bin/env python3
"""
Air Canvas - Customization Example

This example shows how to customize the Air Canvas application
with different settings and features.
"""

import sys
import os

# Add parent directory to path to import air_canvas
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from air_canvas import AirCanvas
import cv2


class CustomAirCanvas(AirCanvas):
    """
    Customized Air Canvas with additional features.
    
    This example shows how to extend the base AirCanvas class
    to add your own features and modifications.
    """
    
    def __init__(self, *args, **kwargs):
        """Initialize with custom settings."""
        super().__init__(*args, **kwargs)
        
        # Add custom colors
        self.colors.extend([
            ((128, 0, 128), "Purple"),
            ((0, 128, 128), "Teal"),
            ((255, 165, 0), "Dark Orange")
        ])
        
        # Custom settings
        self.show_trail = True  # Show drawing trail
        self.trail_length = 10
        self.trail_points = []
        
        print("Custom Air Canvas initialized with extra features!")
    
    def draw_custom_ui(self, frame):
        """Add custom UI elements."""
        # Draw a custom watermark
        cv2.putText(frame, "Custom Edition", 
                   (10, self.frame_height - 200),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 100), 1)
        
        # Draw trail if enabled
        if self.show_trail and len(self.trail_points) > 1:
            for i in range(len(self.trail_points) - 1):
                alpha = (i + 1) / len(self.trail_points)
                color = tuple(int(c * alpha) for c in self.current_color)
                cv2.line(frame, self.trail_points[i], self.trail_points[i + 1],
                        color, 2)
    
    def process_frame(self, frame, hand_landmarks):
        """Override to add custom processing."""
        # Call parent processing
        super().process_frame(frame, hand_landmarks)
        
        # Add current point to trail
        if self.prev_point is not None:
            self.trail_points.append(self.prev_point)
            if len(self.trail_points) > self.trail_length:
                self.trail_points.pop(0)
        else:
            self.trail_points.clear()
        
        # Draw custom UI
        self.draw_custom_ui(frame)


def example_basic_customization():
    """Example 1: Basic customization with different settings."""
    print("\n" + "="*60)
    print("Example 1: Basic Customization")
    print("="*60)
    print("Lower resolution for better performance on slower systems")
    
    app = AirCanvas(
        camera_id=0,
        frame_width=640,  # Lower resolution
        frame_height=480
    )
    app.run()


def example_custom_class():
    """Example 2: Using custom Air Canvas class."""
    print("\n" + "="*60)
    print("Example 2: Custom Class with Extra Features")
    print("="*60)
    print("Additional colors and trail effect")
    
    app = CustomAirCanvas(
        camera_id=0,
        frame_width=1280,
        frame_height=720
    )
    app.run()


def example_headless_mode():
    """Example 3: Headless mode for automated testing."""
    print("\n" + "="*60)
    print("Example 3: Headless Mode")
    print("="*60)
    print("Capture and process without display (for testing)")
    
    import mediapipe as mp
    
    cap = cv2.VideoCapture(0)
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands()
    
    frame_count = 0
    hand_detected_count = 0
    
    print("\nProcessing 100 frames...")
    
    while frame_count < 100:
        ret, frame = cap.read()
        if not ret:
            break
        
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)
        
        if results.multi_hand_landmarks:
            hand_detected_count += 1
        
        frame_count += 1
        
        if frame_count % 10 == 0:
            print(f"Processed {frame_count} frames, "
                  f"hands detected in {hand_detected_count} frames")
    
    cap.release()
    hands.close()
    
    print(f"\nDetection rate: {hand_detected_count/frame_count*100:.1f}%")


def main():
    """Main function to run examples."""
    print("\n" + "="*60)
    print("AIR CANVAS - CUSTOMIZATION EXAMPLES")
    print("="*60)
    
    examples = {
        '1': ('Basic customization (lower resolution)', example_basic_customization),
        '2': ('Custom class with extra features', example_custom_class),
        '3': ('Headless mode (testing)', example_headless_mode)
    }
    
    print("\nAvailable examples:")
    for key, (desc, _) in examples.items():
        print(f"  {key}. {desc}")
    
    print("\nEnter example number (or 'q' to quit): ", end='')
    choice = input().strip()
    
    if choice in examples:
        _, example_func = examples[choice]
        try:
            example_func()
        except KeyboardInterrupt:
            print("\n\nExample interrupted by user.")
        except Exception as e:
            print(f"\n\nError running example: {e}")
    elif choice.lower() == 'q':
        print("Exiting.")
    else:
        print("Invalid choice.")


if __name__ == "__main__":
    main()
