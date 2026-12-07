# 🎮 Virtual Volume Controller

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.9--3.12-green)
![License](https://img.shields.io/badge/license-MIT-orange)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)

Control your system volume using hand gestures through your webcam. Built with Python, OpenCV, MediaPipe, and PyCaw.

## ✨ Features

- 🖐️ Real-time hand gesture recognition
- 🔊 Touchless volume control using thumb-index finger distance
- 📊 Live visual feedback with volume bar and percentage
- 🔄 Smooth volume transitions with exponential smoothing
- 🎯 High accuracy hand tracking
- 🎨 Intuitive and user-friendly interface
- ⌨️ Keyboard shortcuts (mute toggle, quit)
- 📈 FPS counter for performance monitoring
- 🛡️ Error handling and logging

## 📥 Installation

### Prerequisites
- Python 3.9 – 3.12
- Webcam
- Windows OS (for PyCaw)

### Quick Install

```bash
# Clone the repository
git clone https://github.com/ShehryarRaza09/virtual-volume-controller.git
cd virtual-volume-controller

# Install dependencies
pip install -r requirements.txt

# Run the application
python run.py