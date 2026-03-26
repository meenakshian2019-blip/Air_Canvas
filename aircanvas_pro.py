import cv2
import numpy as np
import mediapipe as mp
import time
import math

# Mediapipe setup
mpHands = mp.solutions.hands
hands = mpHands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)
mpDraw = mp.solutions.drawing_utils

# Canvas
canvas = np.zeros((480, 640, 3), dtype=np.uint8)

# Colors
colors = [(255,0,0),(0,255,0),(0,0,255),(0,255,255)]
color_index = 0
draw_color = colors[color_index]

brush_thickness = 5
prev_x, prev_y = 0,0

clear_start = None

cap = cv2.VideoCapture(0)

def fingers_up(lmList):
    fingers=[]
    tips=[8,12,16,20]

    if lmList[4][0] < lmList[3][0]:
        fingers.append(1)
    else:
        fingers.append(0)

    for tip in tips:
        if lmList[tip][1] < lmList[tip-2][1]:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers

def distance(p1,p2):
    return int(math.hypot(p1[0]-p2[0], p1[1]-p2[1]))

while True:
    success,img=cap.read()
    img=cv2.flip(img,1)

    # Draw UI buttons
    for i,color in enumerate(colors):
        cv2.rectangle(img,(i*80,0),(i*80+80,50),color,-1)

    rgb=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
    result=hands.process(rgb)

    if result.multi_hand_landmarks:
        for handLms in result.multi_hand_landmarks:
            lmList=[]
            h,w,_=img.shape

            for id,lm in enumerate(handLms.landmark):
                cx,cy=int(lm.x*w),int(lm.y*h)
                lmList.append((cx,cy))

            fingers=fingers_up(lmList)

            index=lmList[8]
            thumb=lmList[4]

            # Selection Mode (Two Fingers)
            if fingers[1] and fingers[2]:
                prev_x,prev_y=0,0

                if index[1] < 50:
                    color_index=index[0]//80
                    color_index=min(color_index,len(colors)-1)
                    draw_color=colors[color_index]

            # Draw Mode (Index Only)
            elif fingers[1] and not fingers[2]:
                if prev_x==0 and prev_y==0:
                    prev_x,prev_y=index

                cv2.line(canvas,(prev_x,prev_y),index,draw_color,brush_thickness)
                prev_x,prev_y=index

            # Brush Size Control (Thumb + Index)
            if fingers[0] and fingers[1]:
                brush_thickness = distance(thumb,index)//10
                brush_thickness=max(1,brush_thickness)

            # Eraser (Fist)
            if fingers==[0,0,0,0,0]:
                cv2.circle(canvas,index,20,(0,0,0),-1)

            # Clear Canvas (Open Palm Hold)
            if fingers==[1,1,1,1,1]:
                if clear_start is None:
                    clear_start=time.time()
                elif time.time()-clear_start>2:
                    canvas=np.zeros((480,640,3),dtype=np.uint8)
            else:
                clear_start=None

            # Save (Thumb Up)
            if fingers==[1,0,0,0,0]:
                filename=f"drawing_{int(time.time())}.png"
                cv2.imwrite(filename,canvas)
                print("Saved:",filename)
                time.sleep(1)

    # Merge canvas
    gray=cv2.cvtColor(canvas,cv2.COLOR_BGR2GRAY)
    _,inv=cv2.threshold(gray,50,255,cv2.THRESH_BINARY_INV)
    inv=cv2.cvtColor(inv,cv2.COLOR_GRAY2BGR)
    img=cv2.bitwise_and(img,inv)
    img=cv2.bitwise_or(img,canvas)

    cv2.putText(img,f"Brush:{brush_thickness}",(480,30),
                cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,255),2)

    cv2.imshow("AirCanvas Pro",img)

    if cv2.waitKey(1)&0xFF==27:
        break

cap.release()
cv2.destroyAllWindows()