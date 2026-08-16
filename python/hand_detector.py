import cv2
import mediapipe as mp
import pyautogui
import math
import time

from mediapipe.tasks import python
from mediapipe.tasks.python import vision


MODEL_PATH = "models/hand_landmarker.task"


# Configure the hand landmarker
base_options = python.BaseOptions(
    model_asset_path=MODEL_PATH
)

options = vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.7,
    min_hand_presence_confidence=0.7,
    min_tracking_confidence=0.7
)


# Create hand landmarker
landmarker = vision.HandLandmarker.create_from_options(options)


# Open webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("ERROR: Could not open webcam.")
    exit()

print("Hand detector started!")
print("Press ESC to exit.")


frame_timestamp_ms = 0

# Screen size
screen_width, screen_height = pyautogui.size()

# Cursor smoothing
prev_x = 0
prev_y = 0

smoothing = 0.35

# Active camera control area
control_left = 0.15
control_right = 0.85
control_top = 0.15
control_bottom = 0.85

# Pinch detection threshold
pinch_threshold = 0.05

# Click control
pinch_active = False
last_click_time = 0
click_cooldown = 0.5

# Right click control
right_click_active = False
last_right_click_time = 0
right_click_cooldown = 0.7

# Scroll control
previous_wrist_y = None
scroll_threshold = 0.003
scroll_amount = 7

while True:

    success, frame = camera.read()

    if not success:
        print("ERROR: Could not read webcam frame.")
        break

    # Mirror image
    frame = cv2.flip(frame, 1)

    # OpenCV BGR → RGB
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Convert frame to MediaPipe image
    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb_frame
    )

    # Detect hand landmarks
    result = landmarker.detect_for_video(
        mp_image,
        frame_timestamp_ms
    )

    frame_timestamp_ms += 33


    # Draw landmarks
    if result.hand_landmarks:

        for hand in result.hand_landmarks: #<<-----------------------------------------------------you make often changes in this--------------->>
          # -------------------- LANDMARKS --------------------

            index_tip = hand[8]
            index_pip = hand[6]

            middle_tip = hand[12]
            middle_pip = hand[10]

            ring_tip = hand[16]
            ring_pip = hand[14]

            pinky_tip = hand[20]
            pinky_pip = hand[18]

            thumb_tip = hand[4]
          
          # -------------------- GESTURE DETECTION --------------------

            # Check whether fingers are extended
            index_up = index_tip.y < index_pip.y
            middle_up = middle_tip.y < middle_pip.y
            ring_up = ring_tip.y < ring_pip.y
            pinky_up = pinky_tip.y < pinky_pip.y

          # -------------------- PINCH DETECTION --------------------

            thumb_tip = hand[4]

            distance = math.sqrt(
                (thumb_tip.x - index_tip.x) ** 2
                + (thumb_tip.y - index_tip.y) ** 2
            )

            pinching = distance < pinch_threshold

          # -------------------- GESTURE CLASSIFICATION --------------------

            one_finger_gesture = (
                index_up
                and not middle_up
                and not ring_up
                and not pinky_up
                and not pinching
            )

            two_finger_gesture = (
                index_up
                and middle_up
                and not ring_up
                and not pinky_up
                and not pinching
            )

            open_palm = (
                index_up
                and middle_up
                and ring_up
                and pinky_up
                and not pinching
            )
           # ============================================================
          #                    ACTIONS
           # ============================================================

            if pinching:

                # -------------------- LEFT CLICK --------------------

                cv2.putText(
                    frame,
                    "LEFT CLICK",
                    (30, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2
                )

                current_time = time.time()

                if not pinch_active:

                    if current_time - last_click_time >= click_cooldown:

                        pyautogui.click()

                        last_click_time = current_time
                        pinch_active = True

                right_click_active = False
                previous_wrist_y = None


            elif two_finger_gesture:

           # -------------------- RIGHT CLICK --------------------

                cv2.putText(
                    frame,
                    "RIGHT CLICK",
                    (30, 130),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2
                )

                current_time = time.time()

                if not right_click_active:

                    if current_time - last_right_click_time >= right_click_cooldown:

                        pyautogui.rightClick()

                        last_right_click_time = current_time
                        right_click_active = True

                pinch_active = False
                previous_wrist_y = None


            elif open_palm:

           # -------------------- SCROLL --------------------

                cv2.putText(
                    frame,
                    "SCROLL MODE",
                    (30, 170),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2
                )

                current_wrist_y = hand[0].y

                if previous_wrist_y is not None:

                    movement = previous_wrist_y - current_wrist_y

                    if movement > scroll_threshold:

                        pyautogui.scroll(scroll_amount)

                    elif movement < -scroll_threshold:

                        pyautogui.scroll(-scroll_amount)

                previous_wrist_y = current_wrist_y

                pinch_active = False
                right_click_active = False


            elif one_finger_gesture:

           # -------------------- CURSOR MOVEMENT --------------------

                cv2.putText(
                    frame,
                    "INDEX UP",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2
                )

                x = index_tip.x
                y = index_tip.y

                # Clamp fingertip to control region
                x = max(control_left, min(x, control_right))
                y = max(control_top, min(y, control_bottom))

                # Map control region to full screen
                target_x = (
                    (x - control_left)
                    / (control_right - control_left)
                ) * screen_width

                target_y = (
                    (y - control_top)
                    / (control_bottom - control_top)
                ) * screen_height

                # Smooth movement
                current_x = prev_x + (target_x - prev_x) * smoothing
                current_y = prev_y + (target_y - prev_y) * smoothing

                pyautogui.moveTo(
                    current_x,
                    current_y,
                    duration=0
                )

                prev_x = current_x
                prev_y = current_y

                pinch_active = False
                right_click_active = False
                previous_wrist_y = None


            else:

                # No recognized gesture
                pinch_active = False
                right_click_active = False
                previous_wrist_y = None

            # Draw each landmark
            for landmark in hand:

                x = int(landmark.x * width)
                y = int(landmark.y * height)

                cv2.circle(
                    frame,
                    (x, y),
                    5,
                    (0, 255, 0),
                    -1
                )

            # Draw connections
            connections = vision.HandLandmarksConnections.HAND_CONNECTIONS

            for connection in connections:

                start = hand[connection.start]
                end = hand[connection.end]

                start_point = (
                    int(start.x * width),
                    int(start.y * height)
                )

                end_point = (
                    int(end.x * width),
                    int(end.y * height)
                )

                cv2.line(
                    frame,
                    start_point,
                    end_point,
                    (0, 255, 0),
                    2
                )

    height, width, _ = frame.shape

    cv2.rectangle(
        frame,
        (
            int(control_left * width),
            int(control_top * height)
        ),
        (
            int(control_right * width),
            int(control_bottom * height)
        ),
        (255, 0, 0),
        2
    )
    # Display
    cv2.imshow(
        "AI Gesture Mouse - Hand Detection",
        frame
    )


    # ESC
    key = cv2.waitKey(1)

    if key == 27:
        break


camera.release()
cv2.destroyAllWindows()

landmarker.close()

print("Hand detector stopped.")