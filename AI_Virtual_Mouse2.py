import cv2
import time
import numpy as np
import tracking_module as tm
import pyautogui
import tkinter as ui
import tkinter.messagebox as messagebox
import mouse_ui

####################
wCam, hCam = 640, 360
detector = tm.hand_Detection(max_hands=1)

wScr, hScr = pyautogui.size()
frame_redux = 100  # Frame size reduction

post_time = 0.0
prev_loc_x = 0
prev_loc_y = 0
smoothing = 1
curr_loc_x, curr_loc_y = 0, 0
####################

video_capture = cv2.VideoCapture(0)
video_capture.set(3, wCam)
video_capture.set(4, hCam)

disp = ui.Tk()
disp.wm_attributes("-topmost", 1)
disp.wm_attributes("-disabled", 1)

hud = ui.Label(disp)

window_width = 40
window_height = 40

# Mouse functions
NOTDTK = ui.PhotoImage(file="assets/NOTDTK.png")
TRK = ui.PhotoImage(file="assets/TRK.png")
NOTTRK = ui.PhotoImage(file="assets/NOTTRK.png")
LT_clk = ui.PhotoImage(file="assets/LT.png")
RT_clk = ui.PhotoImage(file="assets/RT.png")
SUP = ui.PhotoImage(file="assets/SUP.png")
SDOWN = ui.PhotoImage(file="assets/SDOWN.png")

# Keyboard Shortcuts
ALTF4 = ui.PhotoImage(file="assets/ALTF4.png")
ALTTAB = ui.PhotoImage(file="assets/ALTTAB.png")
VOLUP = ui.PhotoImage(file="assets/VOLUP.png")
VOLDOWN = ui.PhotoImage(file="assets/VOLDOWN.png")
VOLMUTE = ui.PhotoImage(file="assets/VOLMUTE.png")

x_coordinate = int(wScr/2 - window_width/2)
y_coordinate = hScr - window_height # Adjusted for taskbar height
disp.overrideredirect(True)
disp.geometry(f"{window_width}x{window_height}+{x_coordinate}+{y_coordinate}")
disp.focus()

mouse_ui.start_main_window()

while True: #video_capture.isOpened():
        _, frame = video_capture.read()
        frame = cv2.flip(frame, 1)
        
        # 1 Find hand Landmarks
        frame = detector.scan_Hands(frame)
        lmList, bbox = detector.find_pos(frame)
        
        
        if len(lmList) != 0:
                x1, y1 = lmList[9][1:]
                
                # Check which fingers are up
                fingers = detector.fingers_up()
                hud.configure(image=NOTTRK)
                
                
                
                if all(finger == 1 for finger in fingers):
                        hud.configure(image=TRK)
                        
                        x_m = np.interp(x1, (frame_redux, wCam - frame_redux+50), (10, wScr - 10)) * 1.6667
                        y_m = np.interp(y1, (frame_redux, hCam - frame_redux), (10, hScr - 10)) * 1
                        
                        # -----------------------------
                        # Jitter filtering / deadzone
                        # -----------------------------
                        movement_threshold = 12  # pixels
                        
                        dx = x_m - prev_loc_x
                        dy = y_m - prev_loc_y
                        
                        distance = (dx ** 2 + dy ** 2) ** 0.5
                        
                        # Ignore tiny hand jitters
                        if distance > movement_threshold:
                                # Smoothen Value
                                curr_loc_x = prev_loc_x + (x_m - prev_loc_x) / smoothing
                                curr_loc_y = prev_loc_y + (y_m - prev_loc_y) / smoothing
                                
                                # Move Mouse
                                pyautogui.moveTo(curr_loc_x, curr_loc_y)
                                
                                # Update previous location variables
                                prev_loc_x, prev_loc_y = curr_loc_x, curr_loc_y
                        
                        last_scroll_time = time.time()
                        scroll_delay = 0  # smaller = faster/smoother
                        scroll_speed = 200  # smaller scroll amount
                        last_volume_time = 0
                        volume_delay = 0.25
                
                if fingers[0] == 1 and fingers[1] == 1 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 0:
                        hud.configure(image=LT_clk)
                        pyautogui.leftClick()
                        time.sleep(0.2)
                
                
                
                if fingers[0] == 1 and fingers[1] == 0 and fingers[2] == 1 and fingers[3] == 1 and fingers[4] == 1:
                        hud.configure(image=SUP)
                        current_time = time.time()
                        if current_time - last_scroll_time > scroll_delay:
                                pyautogui.scroll(scroll_speed)
                                last_scroll_time = current_time
                        
                
                if fingers[0] == 1 and fingers[1] == 0 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 1:
                        hud.configure(image=SDOWN)
                        current_time = time.time()
                        if current_time - last_scroll_time > scroll_delay:
                                pyautogui.scroll(-scroll_speed)
                                last_scroll_time = current_time

                
                if fingers[0] == 1 and fingers[1] == 1 and fingers[2] == 1 and fingers[3] == 0 and fingers[4] == 0:
                        hud.configure(image=RT_clk)
                        pyautogui.rightClick()
                        time.sleep(0.2)
                        
                if fingers[0] == 0 and fingers[1] == 1 and fingers[2] == 1 and fingers[3] == 1 and fingers[4] == 1:
                        hud.configure(image=ALTF4)
                        pyautogui.hotkey('alt', 'f4')
                        time.sleep(0.5)
                
                if fingers[0] == 1 and fingers[1] == 1 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 1:
                        
                        # Thumb ↔ Index distance
                        length, frame, lineInfo = detector.find_dist(4, 8, frame)
                        
                        # Hand size reference
                        hand_size, _, _ = detector.find_dist(0, 9, frame)
                        
                        # Normalize distance
                        ratio = length / hand_size
                        
                        current_time = time.time()
                        
                        # Prevent spamming
                        if current_time - last_volume_time > volume_delay:
                                
                                # MUTE (fingers very close)
                                if ratio < 0.50:
                                        
                                        hud.configure(image=VOLMUTE)
                                        
                                        pyautogui.press("volumemute")
                                        
                                        last_volume_time = current_time
                                
                                        time.sleep(1)
                                
                                # VOLUME DOWN
                                elif 0.50 <= ratio < 0.75:
                                        
                                        hud.configure(image=VOLDOWN)
                                        
                                        pyautogui.press("volumedown")
                                        
                                        last_volume_time = current_time
                                
                                
                                # VOLUME UP
                                elif ratio >= 0.75:
                                        
                                        hud.configure(image=VOLUP)
                                        
                                        pyautogui.press("volumeup")
                                        
                                        last_volume_time = current_time
                                
                if fingers[0] == 0 and fingers[1] == 0 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 0:
                        result = messagebox.askyesno("Virtual Mouse", "Warning! Virtual mouse is deactivated.\n\n Do you want stop using Virtual Mouse? \n\n (Hint: Use the keyboard to choose.) \n\n If window is not active use ALT + TAB")
                        if result:
                                mouse_ui.close_main_window()
                                break
                        
                if fingers[0] == 1 and fingers[1] == 0 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 0:
                        hud.configure(image=ALTTAB)
                        clicked = False
                        if not clicked:

                                pyautogui.keyDown('alt')  # Press and hold the 'Alt' key
                                pyautogui.press('tab')  # Tap the 'Tab' key
                                clicked = True
                                time.sleep(0.4)
                else:
                        clicked = False
                        pyautogui.keyUp('alt')
        else:
                hud.configure(image=NOTDTK)

        hud.pack()
        hud.update()
        
        # 12. Display
        # cv2.namedWindow('Video', cv2.WINDOW_NORMAL)
        # screen_width = 1920  # Update with your screen resolution
        # screen_height = 1080  # Update with your screen resolution
        # window_width = 400
        # window_height = 300
        # window_x = screen_width - window_width
        # window_y = screen_height - window_height
        # cv2.resizeWindow('Video', 320, 180)
        # cv2.moveWindow("Video", window_x, window_y)
        # cv2.imshow("Video", frame)
        
        disp.update()
        if cv2.waitKey(1) == ord("q"):
                mouse_ui.close_main_window()
                disp.destroy()
                break
video_capture.release()
cv2.destroyAllWindows()
