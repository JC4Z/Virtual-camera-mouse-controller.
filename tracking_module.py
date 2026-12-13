import cv2
import mediapipe as mp
import math


class hand_Detection():
    def __init__(self, mode=False, max_hands=1, detect_confidence=0.3, track_confidence=0.3):
        self.mode = mode
        self.max_hands = max_hands
        self.detect_Confidence = detect_confidence
        self.track_Confidence = track_confidence

        self.mediapipe_Hands = mp.solutions.hands
        self.human_hands = self.mediapipe_Hands.Hands(self.mode, self.max_hands, int(self.detect_Confidence),
                                                      int(self.track_Confidence))

        self.mediapipe_Draw = mp.solutions.drawing_utils
        self.finger_tip_id = [2, 8, 12, 16, 20]

    def scan_Hands(self, frame, draw=True):
        # frame_color =cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        self.output = self.human_hands.process(frame)  # frame_color

        if self.output.multi_hand_landmarks:
            for human_hands_landmarks in self.output.multi_hand_landmarks:
                if draw:
                    self.mediapipe_Draw.draw_landmarks(frame, human_hands_landmarks,
                                                       self.mediapipe_Hands.HAND_CONNECTIONS)

        return frame

    def find_pos(self, frame, no_of_hands=0, draw=True):
        x_coord_list = []
        y_coord_list = []
        bbox = []

        self.lmList = []
        if self.output.multi_hand_landmarks:
            user_Hand = self.output.multi_hand_landmarks[no_of_hands]
            for id, lm in enumerate(user_Hand.landmark):
                h, w, c = frame.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                x_coord_list.append(cx)
                y_coord_list.append(cy)
                self.lmList.append([id, cx, cy])
                if draw:
                    cv2.circle(frame, (cx, cy), 5, (0, 0, 0), cv2.FILLED)

            x_min, x_max = min(x_coord_list), max(x_coord_list)
            y_min, y_max = min(y_coord_list), max(y_coord_list)
            bbox = x_min, y_min, x_max, y_max

            if draw:
                cv2.rectangle(frame, (x_min - 20, y_min - 20), (x_max + 20, y_max + 20), (0, 255, 0), 2)

        return self.lmList, bbox

    def fingers_up(self):
        fingers = []

        # Thumb
        if self.lmList[self.finger_tip_id[0]][1] > self.lmList[self.finger_tip_id[0] - 1][1]:
            fingers.append(0)
        else:
            fingers.append(1)

        # Fingers
        for i in range(1, 5):
            if self.lmList[self.finger_tip_id[i]][2] < self.lmList[self.finger_tip_id[i] - 2][2]:
                fingers.append(1)
            else:
                fingers.append(0)
        # TotalFingers = fingers.count(1)
        return fingers

    def find_dist(self, p1, p2, frame, draw=True, r=15, t=3):
        x1, y1 = self.lmList[p1][1:]
        x2, y2 = self.lmList[p2][1:]
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

        if draw:
            cv2.line(frame, (x1, y1), (x2, y2), (255, 0, 255), t)
            cv2.circle(frame, (x1, y1), r, (255, 0, 255), cv2.FILLED)
            cv2.circle(frame, (x2, y2), r, (255, 0, 255), cv2.FILLED)
            cv2.circle(frame, (cx, cy), r, (255, 0, 255), cv2.FILLED)
        length = math.hypot(x2 - x1, y2 - y1)

        return length, frame, [x1, y1, x2, y2, cx, cy]


# def main():
#     video_capture = cv2.VideoCapture(0)
#
#     detect = hand_Detection()
#
#     while True:
#         _, frame = video_capture.read()
#
#         frame = detect.scan_Hands(frame)
#         lmList, bbox = detect.find_pos(frame)
#
#
# if __name__ == "__main__":
#     main()
