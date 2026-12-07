import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

try:
    from src.main import main
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("\nMake sure you have installed all requirements:")
    print("  pip install -r requirements.txt")
    print("\nOr install manually:")
    print("  pip install opencv-python mediapipe numpy pycaw comtypes")
    sys.exit(1)

if __name__ == '__main__':
    if sys.version_info < (3, 9):
        print("Error: Python 3.9 or higher is required")
        sys.exit(1)
    
    try:
        import cv2
        import mediapipe
        import pycaw
    except ImportError as e:
        print(f"Error: Missing required package: {e}")
        print("Please install requirements: pip install -r requirements.txt")
        sys.exit(1)
    
    main()
