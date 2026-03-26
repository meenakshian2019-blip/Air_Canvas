import cv2
import numpy as np
import mediapipe as mp

# Initialize mediapipe hand module
mpHands = mp.solutions.hands
hands = mpHands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)
mpDraw = mp.solutions.drawing_utils

# Canvas setup
canvas = np.zeros((480, 640, 3), dtype=np.uint8)

# Previous finger position
prev_x, prev_y = 0, 0

# Start webcam
cap = cv2.VideoCapture(0)

def fingers_up(hand_landmarks):
    tips = [8, 12, 16, 20]
    fingers = []

    # Thumb
    if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Other 4 fingers
    for tip in tips:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers

while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)

    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        for handLms in result.multi_hand_landmarks:

            lmList = []
            h, w, c = img.shape

            for id, lm in enumerate(handLms.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lmList.append((cx, cy))

            fingers = fingers_up(handLms)

            index_x, index_y = lmList[8]

            # ✋ Only index finger = DRAW MODE
            if fingers == [0,1,0,0,0]:
                cv2.circle(img, (index_x, index_y), 8, (0,255,0), -1)

                if prev_x == 0 and prev_y == 0:
                    prev_x, prev_y = index_x, index_y

                cv2.line(canvas, (prev_x, prev_y), (index_x, index_y), (0,255,0), 5)
                prev_x, prev_y = index_x, index_y

            # ✌️ Two fingers = STOP DRAWING
            elif fingers == [0,1,1,0,0]:
                prev_x, prev_y = 0, 0

            # 🖐️ Five fingers = CLEAR
            elif fingers == [1,1,1,1,1]:
                canvas = np.zeros((480, 640, 3), dtype=np.uint8)

            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

    # Merge canvas and webcam
    gray_canvas = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
    _, inv = cv2.threshold(gray_canvas, 50, 255, cv2.THRESH_BINARY_INV)
    inv = cv2.cvtColor(inv, cv2.COLOR_GRAY2BGR)

    img = cv2.bitwise_and(img, inv)
    img = cv2.bitwise_or(img, canvas)

    cv2.putText(img, "Index Finger = Draw | Two Fingers = Stop | Open Palm = Clear",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)

    cv2.imshow("Air Canvas", img)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()