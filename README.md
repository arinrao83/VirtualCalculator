Virtual Calculator with Hand Gesture Control
A modern virtual calculator application that allows users to interact and perform calculations using hand gestures detected via a webcam. Built with Python, OpenCV, and MediaPipe, the project features a sleek, rounded UI inspired by the iPhone calculator with real-time hand tracking and hover effects.

Features
Hand gesture detection: Uses MediaPipe to detect hand landmarks and interpret finger positions for interaction.

Virtual calculator UI: Custom-designed with rounded buttons and smooth hover effects.

Calculator operations: Supports basic arithmetic (+, -, *, /), percentage, negation (+/-), clear (AC), backspace (<), and equals (=).

Hover-based input: Interactions triggered by holding the finger over a button for a short duration.

Real-time feedback: Buttons highlight on hover for intuitive user experience.

Demo
(You can add a GIF or screenshot here showcasing the calculator UI and gesture controls)

Installation & Setup
Prerequisites:

Python 3.7 or later

Webcam or built-in camera

Install dependencies:

bash
Copy
Edit
pip install opencv-python mediapipe numpy
Run the application:

bash
Copy
Edit
python main.py
Usage
Open the application; the webcam feed will display the calculator UI.

Use your index finger to hover over buttons on the calculator.

Hold your finger over a button for ~0.4 seconds to "click" it.

The display updates with your input and calculation results.

Press q to quit the application.

Code Overview
Hand Detection: Uses MediaPipe's hand landmarks to track fingertip position.

UI Rendering: OpenCV draws rounded rectangles and text for buttons and display.

Hover Logic: Measures how long the fingertip hovers over a button to register clicks.

Calculator Logic: Parses and evaluates arithmetic expressions safely.

Potential Improvements
Add support for multi-hand gestures or more advanced controls.

Improve error handling and expression validation.

Add sound effects or haptic feedback.

Deploy as a web application for broader accessibility.

Integrate with voice commands for hybrid input.

Technologies Used
Python 3

OpenCV

MediaPipe

NumPy

