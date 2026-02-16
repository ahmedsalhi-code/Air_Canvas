#!/usr/bin/env python3
"""
System test script for Air Canvas
Compatible with MediaPipe 0.10.30+ (new API)
"""

import sys


def test_imports():
    """Test if all required packages are installed."""
    print("=" * 60)
    print("Testing Package Imports...")
    print("=" * 60)
    
    try:
        import cv2
        print(f"✓ OpenCV installed (version {cv2.__version__})")
    except ImportError as e:
        print(f"✗ OpenCV not found: {e}")
        return False
    
    try:
        import mediapipe as mp
        print(f"✓ MediaPipe installed (version {mp.__version__})")
        
        # Check API structure
        if hasattr(mp, 'tasks'):
            print("  → Using Tasks API (new)")
        elif hasattr(mp, 'solutions'):
            print("  → Using Solutions API (legacy)")
        else:
            print("  ⚠️  Unknown API structure")
            print(f"  Available: {dir(mp)}")
        
    except ImportError as e:
        print(f"✗ MediaPipe not found: {e}")
        return False
    
    try:
        import numpy as np
        print(f"✓ NumPy installed (version {np.__version__})")
    except ImportError as e:
        print(f"✗ NumPy not found: {e}")
        return False
    
    print("\n✓ All packages installed successfully!\n")
    return True


def test_camera():
    """Test camera availability."""
    print("=" * 60)
    print("Testing Camera...")
    print("=" * 60)
    
    try:
        import cv2
        
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("✗ Camera failed to open")
            print("  Try:")
            print("  - Close other apps using camera")
            print("  - Check camera permissions")
            print("  - Try different camera ID")
            return False
        
        print("✓ Camera opened successfully")
        
        ret, frame = cap.read()
        if not ret:
            print("✗ Failed to capture frame")
            cap.release()
            return False
        
        h, w = frame.shape[:2]
        print(f"✓ Frame captured (size: {w}x{h})")
        
        cap.release()
        print("\n✓ Camera test passed!\n")
        return True
        
    except Exception as e:
        print(f"✗ Camera test failed: {e}")
        return False


def test_mediapipe_tasks():
    """Test MediaPipe Tasks API."""
    print("=" * 60)
    print("Testing MediaPipe Tasks API...")
    print("=" * 60)
    
    try:
        import mediapipe as mp
        from mediapipe.tasks import python
        from mediapipe.tasks.python import vision
        
        print("✓ MediaPipe Tasks API available")
        
        # Test basic import
        print("✓ Can import vision tasks")
        
        print("\n✓ MediaPipe Tasks test passed!\n")
        return True
        
    except Exception as e:
        print(f"  Note: Tasks API not available ({e})")
        print("  Will try Solutions API instead")
        return False


def test_mediapipe_solutions():
    """Test MediaPipe Solutions API."""
    print("=" * 60)
    print("Testing MediaPipe Solutions API...")
    print("=" * 60)
    
    try:
        import cv2
        import mediapipe as mp
        
        if not hasattr(mp, 'solutions'):
            print("✗ Solutions API not available")
            return False
        
        mp_hands = mp.solutions.hands
        hands = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.5
        )
        
        print("✓ MediaPipe Solutions initialized")
        
        # Test with dummy frame
        cap = cv2.VideoCapture(0)
        ret, frame = cap.read()
        
        if ret:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb_frame)
            print("✓ MediaPipe processing successful")
            
            if results.multi_hand_landmarks:
                print(f"✓ Hand detected!")
            else:
                print("  Note: No hand in frame (normal)")
        
        cap.release()
        hands.close()
        print("\n✓ MediaPipe Solutions test passed!\n")
        return True
        
    except Exception as e:
        print(f"✗ Solutions test failed: {e}")
        return False


def main():
    """Run all tests."""
    print("\n")
    print("╔════════════════════════════════════════════════════════════╗")
    print("║         AIR CANVAS - SYSTEM CHECK & VERIFICATION           ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print()
    
    # Test imports
    imports_ok = test_imports()
    if not imports_ok:
        print("\n❌ FAILED: Install required packages:")
        print("   pip install opencv-python mediapipe numpy")
        sys.exit(1)
    
    # Test camera
    camera_ok = test_camera()
    if not camera_ok:
        print("\n⚠️  WARNING: Camera test failed")
        print("   Air Canvas requires a working camera")
        print("   Please fix camera issues before running")
    
    # Test MediaPipe - try both APIs
    tasks_ok = test_mediapipe_tasks()
    solutions_ok = False
    
    if not tasks_ok:
        solutions_ok = test_mediapipe_solutions()
    
    mediapipe_ok = tasks_ok or solutions_ok
    
    if not mediapipe_ok:
        print("\n❌ FAILED: MediaPipe test failed")
        print("\nYour MediaPipe installation has issues.")
        print("\nTry:")
        print("  pip uninstall mediapipe")
        print("  pip install mediapipe")
        sys.exit(1)
    
    # All tests passed
    print("=" * 60)
    if camera_ok:
        print("✅ ALL TESTS PASSED!")
    else:
        print("⚠️  TESTS PASSED (except camera)")
    print("=" * 60)
    print()
    
    if camera_ok:
        print("Your system is ready to run Air Canvas!")
        print("Run the application with:")
        print("  python src/air_canvas.py")
    else:
        print("Fix camera issues before running Air Canvas")
        print("Check:")
        print("  - Camera is connected")
        print("  - No other app is using camera")
        print("  - Camera permissions are granted")
    
    print()
    print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user.")
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
