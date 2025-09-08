import cv2
import mediapipe as mp
import time
import winsound

# Initialize Mediapipe models
mp_face_mesh = mp.solutions.face_mesh.FaceMesh(refine_landmarks=True)
mp_pose = mp.solutions.pose.Pose()
cap = cv2.VideoCapture(0)
cv2.namedWindow("Posture Monitor", cv2.WINDOW_AUTOSIZE)
last_alert = 0
eye_closed_start = None

def beep():
    winsound.Beep(1000, 300)

def is_eye_closed(landmarks):
    # Simple closed-eye detection (can be improved)
    left_eye_top = landmarks[159]
    left_eye_bottom = landmarks[145]
    dist = abs(left_eye_top.y - left_eye_bottom.y)
    return dist < 0.01  # threshold for closed eyes

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    face = mp_face_mesh.process(rgb)
    pose = mp_pose.process(rgb)
    h, w, _ = frame.shape

    # Track which alert is active to avoid overlapping messages
    active_alert = None
    alert_priority = 0  # Higher value = higher priority

    if face.multi_face_landmarks and pose.pose_landmarks:
        landmarks = face.multi_face_landmarks[0].landmark
        pose_landmarks = pose.pose_landmarks.landmark
        left_eye = landmarks[33]
        right_eye = landmarks[263]
        nose = landmarks[1]

        # Head tilt detection (left/right)
        dx = (right_eye.x - left_eye.x) * w
        dy = (right_eye.y - left_eye.y) * h
        angle = abs(dy/dx) if dx != 0 else 0
        if angle > 0.3:
            if alert_priority < 2:
                active_alert = (["Straighten your head!"], (50, 50), (0,255,0))
                alert_priority = 2

        # Yawn detection (simple: mouth open wide)
        mouth_top = landmarks[13]
        mouth_bottom = landmarks[14]
        mouth_open = abs(mouth_top.y - mouth_bottom.y)
        if mouth_open > 0.03:  # threshold for yawn
            # Always give yawn highest priority
            # cv2.putText(frame, "You are yawning!", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
            # cv2.putText(frame, "Drink coffee or do some exercises.", (50, 180), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
            active_alert = (["You are yawning!", "Drink coffee or do some exercises."], (50, 150), (0,255,0))
            alert_priority = 10
        else:
            # Closed eyes detection
            if is_eye_closed(landmarks):
                if eye_closed_start is None:
                    eye_closed_start = time.time()
                elif time.time() - eye_closed_start > 3:
                    if alert_priority < 3:
                        active_alert = (["You look tired! Take a break."], (50, 100), (0,255,0))
                        alert_priority = 3
            else:
                eye_closed_start = None

        # Bad sitting posture detection
        left_shoulder = pose_landmarks[11]
        right_shoulder = pose_landmarks[12]
        left_hip = pose_landmarks[23]
        right_hip = pose_landmarks[24]
        nose_pose = pose_landmarks[0]

        # Leaning to the side (shoulders not level)
        shoulder_diff = abs(left_shoulder.y - right_shoulder.y)
        shoulder_x_diff = abs(left_shoulder.x - right_shoulder.x)
        if shoulder_diff > 0.05 and shoulder_x_diff > 0.15:
            if alert_priority < 5:
                active_alert = (["You are leaning to the side!", "Sit straight."], (50, 200), (0,255,0))
                alert_priority = 5

    # Leaning too far backward (nose behind hips)
    # if nose_pose.z > left_hip.z + 0.15 and nose_pose.z > right_hip.z + 0.15:
    #     if alert_priority < 1:
            #         active_alert = (["You are leaning too far backward!"], (50, 250), (0,255,0))
    #         alert_priority = 1

    # Leaning too far forward (nose in front of hips)
    # if nose_pose.z < left_hip.z - 0.15 and nose_pose.z < right_hip.z - 0.15:
    #     if alert_priority < 1:
            #         active_alert = (["You are leaning too far forward! Sit upright."], (50, 300), (0,255,0))
    #         alert_priority = 1

        # Show only one alert at a time, with cooldown
        if active_alert and time.time() - last_alert > 10:
            msgs, pos, _ = active_alert
            for i, line in enumerate(msgs):
                cv2.putText(frame, line, (pos[0], pos[1] + i*30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
            beep()
            last_alert = time.time()
            alert_end_time = last_alert + 5
        else:
            alert_priority = 0

    # Show last alert message for longer
    if 'alert_end_time' in locals() and time.time() < alert_end_time and 'active_alert' in locals() and active_alert:
        msgs, pos, _ = active_alert
        for i, line in enumerate(msgs):
            cv2.putText(frame, line, (pos[0], pos[1] + i*30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

    # Show image
    cv2.imshow("Posture Monitor", frame)
    key = cv2.waitKey(5) & 0xFF
    # Exit on Q or if window is closed (cv2.getWindowProperty returns -1)
    if key == ord('q') or key == ord('Q'):
        break
    if cv2.getWindowProperty("Posture Monitor", cv2.WND_PROP_VISIBLE) < 1:
        break

cap.release()
cv2.destroyAllWindows()
