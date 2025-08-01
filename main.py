import cv2
import mediapipe as mp
import time
import numpy as np

# Initialize MediaPipe Hands
mpHands = mp.solutions.hands
hands = mpHands.Hands()
mpDraw = mp.solutions.drawing_utils

# Button layout
btnLabels = [
    ["AC", "+/-", "%", "/"],
    ["7", "8", "9", "x"],
    ["4", "5", "6", "-"],
    ["1", "2", "3", "+"],
    ["0", ".", "=", "<"],
]

# UI Configuration
btnWidth, btnHeight = 150, 120
strtX, strtY = 50, 100

# Calculator State
hoverStrtTime = 0
hoveringBtn = None
inputExp = ""
resultDis = False

# Color constants
BORDER_COLOR = (9, 159, 255)  # OpenCV BGR (This is RGB(255,159,9))
FILL_COLOR = (50, 50, 50)
HOVER_COLOR = (80, 80, 80)
TEXT_COLOR = (255, 255, 255)
DISPLAY_BG_COLOR = (30, 30, 30)
DISPLAY_BORDER_COLOR = (255, 159, 9)

# ----------- Helper Functions -----------

def draw_display(frame, text):
    x, y, w, h = 50, 20, 650, 60
    cv2.rectangle(frame, (x, y), (x + w, y + h), DISPLAY_BG_COLOR, -1)
    cv2.rectangle(frame, (x, y), (x + w, y + h), DISPLAY_BORDER_COLOR, 3, lineType=cv2.LINE_AA)
    font = cv2.FONT_HERSHEY_SIMPLEX
    text_size = cv2.getTextSize(text, font, 2, 3)[0]
    textX = x + w - text_size[0] - 20
    textY = y + (h + text_size[1]) // 2
    cv2.putText(frame, text, (textX, textY), font, 2, TEXT_COLOR, 3)

def round_rectangle(img, pt1, pt2, color, thickness=1, radius=20):
    x1, y1 = pt1
    x2, y2 = pt2

    if thickness < 0:
        # Filled rounded rectangle
        cv2.rectangle(img, (x1 + radius, y1), (x2 - radius, y2), color, thickness=-1, lineType=cv2.LINE_AA)
        cv2.rectangle(img, (x1, y1 + radius), (x2, y2 - radius), color, thickness=-1, lineType=cv2.LINE_AA)
        cv2.circle(img, (x1 + radius, y1 + radius), radius, color, thickness=-1, lineType=cv2.LINE_AA)
        cv2.circle(img, (x2 - radius, y1 + radius), radius, color, thickness=-1, lineType=cv2.LINE_AA)
        cv2.circle(img, (x1 + radius, y2 - radius), radius, color, thickness=-1, lineType=cv2.LINE_AA)
        cv2.circle(img, (x2 - radius, y2 - radius), radius, color, thickness=-1, lineType=cv2.LINE_AA)
    else:
        # Border only rounded rectangle
        cv2.line(img, (x1 + radius, y1), (x2 - radius, y1), color, thickness, lineType=cv2.LINE_AA)
        cv2.line(img, (x1 + radius, y2), (x2 - radius, y2), color, thickness, lineType=cv2.LINE_AA)
        cv2.line(img, (x1, y1 + radius), (x1, y2 - radius), color, thickness, lineType=cv2.LINE_AA)
        cv2.line(img, (x2, y1 + radius), (x2, y2 - radius), color, thickness, lineType=cv2.LINE_AA)
        cv2.ellipse(img, (x1 + radius, y1 + radius), (radius, radius), 180, 0, 90, color, thickness, lineType=cv2.LINE_AA)
        cv2.ellipse(img, (x2 - radius, y1 + radius), (radius, radius), 270, 0, 90, color, thickness, lineType=cv2.LINE_AA)
        cv2.ellipse(img, (x1 + radius, y2 - radius), (radius, radius), 90, 0, 90, color, thickness, lineType=cv2.LINE_AA)
        cv2.ellipse(img, (x2 - radius, y2 - radius), (radius, radius), 0, 0, 90, color, thickness, lineType=cv2.LINE_AA)

def evaluate_expression(expr):
    try:
        return str(eval(expr.replace("x", "*")))
    except:
        return "Error"

class Button:
    def __init__(self, x, y, w, h, label):
        self.pos = (x, y)
        self.size = (w, h)
        self.label = label

    def draw(self, frame, isHover=False):
        x, y = self.pos
        w, h = self.size
        fill_color = HOVER_COLOR if isHover else FILL_COLOR

        round_rectangle(frame, (x, y), (x + w, y + h), fill_color, thickness=-1, radius=30)
        round_rectangle(frame, (x, y), (x + w, y + h), BORDER_COLOR, thickness=3, radius=30)

        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 1.7 if len(self.label) == 1 else 1.4
        text_size = cv2.getTextSize(self.label, font, font_scale, 3)[0]
        text_x = x + (w - text_size[0]) // 2
        text_y = y + (h + text_size[1]) // 2
        cv2.putText(frame, self.label, (text_x, text_y), font, font_scale, TEXT_COLOR, 3, lineType=cv2.LINE_AA)

    def checkClick(self, x, y):
        px, py = self.pos
        w, h = self.size
        return px < x < px + w and py < y < py + h

# Setup buttons
buttonList = []
for i, row in enumerate(btnLabels):
    for j, label in enumerate(row):
        x = strtX + j * (btnWidth + 20)
        y = strtY + i * (btnHeight + 20)
        w = btnWidth  
        buttonList.append(Button(x, y, w, btnHeight, label))

# Main loop
cap = cv2.VideoCapture(0)

while True:
    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    draw_display(frame, inputExp if inputExp else "0")

    rgbFrame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgbFrame)

    if result.multi_hand_landmarks:
        for hand in result.multi_hand_landmarks:
            mpDraw.draw_landmarks(frame, hand, mpHands.HAND_CONNECTIONS)

            lmList = []
            h, w, _ = frame.shape
            for lm in hand.landmark:
                lmList.append((int(lm.x * w), int(lm.y * h)))

            if lmList:
                fx, fy = lmList[8]
                hovered = False

                for btn in buttonList:
                    if btn.checkClick(fx, fy):
                        hovered = True

                        if hoveringBtn != btn:
                            hoveringBtn = btn
                            hoverStrtTime = time.time()
                        else:
                            if time.time() - hoverStrtTime > 0.4:
                                label = btn.label
                                

                                if label == "AC":
                                    inputExp = ""
                                    resultDis = False

                                elif label == "<":
                                    inputExp = inputExp[:-1]

                                elif label == "=":
                                    inputExp = evaluate_expression(inputExp)
                                    resultDis = True

                                elif label == "+/-":
                                    if inputExp.startswith("-"):
                                        inputExp = inputExp[1:]
                                    else:
                                        inputExp = "-" + inputExp

                                elif label == "%":
                                    try:
                                        inputExp = str(float(inputExp) / 100)
                                        resultDis = True
                                    except:
                                        inputExp = "Error"
                                        resultDis = True

                                elif label in ["+", "-", "/", "x"]:
                                    if inputExp and inputExp[-1] not in "+-/*":
                                        inputExp += "*" if label == "x" else label

                                else:
                                    if resultDis:
                                        inputExp = label
                                        resultDis = False
                                    else:
                                        inputExp += label

                                hoveringBtn = None
                                time.sleep(0.5)
                        break

                if not hovered:
                    hoveringBtn = None

    # Draw all buttons with hover effect
    for btn in buttonList:
        is_hover = (hoveringBtn == btn)
        btn.draw(frame, is_hover)

    cv2.imshow("Virtual Calculator", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
