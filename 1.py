import cv2 ,time, pyautogui
import mediapipe as mp
hands =mp.solutions.hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
draw=mp.solutions.drawing_utils
cap=cv2.VideoCapture(0)
cap.set(3, 640); cap.set(4, 480)
last_scroll = time.time()
def get_gesture(lm, hand):
    tips=[8,12,16,20]
    fingers=[lm.landmark[t].y < lm.landmark[t - 2].y for t in tips]
    thumb=lm.landmark[4].x > lm.landmark[3].x if hand == "right" else lm.landmark[4].x < lm.landmark[3].x
    return "up" if sum(fingers) + thumb == 5 else "down" if sum(fingers) == 0 else "none"
print("Open palm = scroll up | Fist = scroll | q = quit")
while cap.isOpened():
    ret, frame= cap.read()
    if not ret: break
    img = cv2.flip(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB),1)
    result=hands.process(img)
    gesture, hand = "none", "?"
    if result.multi_hand_landmarks:
        for lm, h in zip(result.multi_hand_landmarks, result.multi_handedness):
             hand = h.classification[0].label
             gesture=get_gesture(lm,hand)
             draw.draw_landmarks(img,lm,mp.solutions.hands.HAND_CONNECTIONS)
             if time.time() - last_scroll > 1:
                 pyautogui.scroll(300 if gesture == "up" else -300 if gesture == "down" else 0)
                 last_scroll=time.time()
    fps=1/max(0.001, time.time() - last_scroll)
    cv2.putText(img, f"{gesture} | {hand}", (10,30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,0,0), 1)
    cv2.imshow("Scroll",cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    if cv2.waitKey(1) & 0xFF == ord('q'): break
cap.release();cv2.destroyAllWindows()