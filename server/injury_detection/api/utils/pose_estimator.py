import cv2
import mediapipe as mp
import numpy as np
import tempfile
import math
import os

mp_pose = mp.solutions.pose


# -----------------------------
# Utility: Angle calculation
# -----------------------------
def calculate_angle(a, b, c):
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - \
              np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = abs(radians * 180.0 / np.pi)

    if angle > 180:
        angle = 360 - angle

    return angle


# -----------------------------
# Posture checks (6 exercises)
# -----------------------------
def check_squat_posture(lm):
    hip = [lm[23].x, lm[23].y]
    knee = [lm[25].x, lm[25].y]
    ankle = [lm[27].x, lm[27].y]

    angle = calculate_angle(hip, knee, ankle)

    if angle < 70:
        return {"fault": "Squat too deep", "risk": 65}
    elif angle > 160:
        return {"fault": "Insufficient squat depth", "risk": 55}
    return {"fault": "Good posture", "risk": 25}


def check_lunge_posture(lm):
    hip = [lm[23].x, lm[23].y]
    knee = [lm[25].x, lm[25].y]
    ankle = [lm[27].x, lm[27].y]

    angle = calculate_angle(hip, knee, ankle)

    if angle < 75:
        return {"fault": "Knee bending too much", "risk": 60}
    elif angle > 160:
        return {"fault": "Shallow lunge", "risk": 50}
    return {"fault": "Good posture", "risk": 25}


def check_pushup_posture(lm):
    shoulder = [lm[11].x, lm[11].y]
    elbow = [lm[13].x, lm[13].y]
    wrist = [lm[15].x, lm[15].y]

    angle = calculate_angle(shoulder, elbow, wrist)

    if angle < 40:
        return {"fault": "Elbow over-bending", "risk": 70}
    elif angle > 170:
        return {"fault": "Incomplete pushup", "risk": 55}
    return {"fault": "Good posture", "risk": 30}


def check_bridge_posture(lm):
    shoulder = [lm[11].x, lm[11].y]
    hip = [lm[23].x, lm[23].y]
    knee = [lm[25].x, lm[25].y]

    angle = calculate_angle(shoulder, hip, knee)

    if angle < 150:
        return {"fault": "Hips not lifted enough", "risk": 60}
    elif angle > 185:
        return {"fault": "Lower back overextension", "risk": 70}
    return {"fault": "Good posture", "risk": 25}


def check_leg_raise_posture(lm):
    hip = [lm[23].x, lm[23].y]
    knee = [lm[25].x, lm[25].y]
    ankle = [lm[27].x, lm[27].y]

    angle = calculate_angle(hip, knee, ankle)

    if angle < 160:
        return {"fault": "Knees bending during leg raise", "risk": 55}
    return {"fault": "Good posture", "risk": 25}


def check_mountain_climber_posture(lm):
    shoulder = [lm[11].x, lm[11].y]
    hip = [lm[23].x, lm[23].y]
    ankle = [lm[27].x, lm[27].y]

    angle = calculate_angle(shoulder, hip, ankle)

    if angle < 150:
        return {"fault": "Hips sagging", "risk": 65}
    elif angle > 185:
        return {"fault": "Hips too high", "risk": 60}
    return {"fault": "Good posture", "risk": 30}


# -----------------------------
# Posture evaluator
# -----------------------------
def evaluate_posture(exercise, lm):
    checks = {
        "Jumping Squats": check_squat_posture,
        "Lunges": check_lunge_posture,
        "Pushups": check_pushup_posture,
        "Bridges": check_bridge_posture,
        "Leg Raises": check_leg_raise_posture,
        "Mountain Climbers": check_mountain_climber_posture,
    }

    return checks.get(
        exercise,
        lambda _: {"fault": "Unknown exercise", "risk": 0}
    )(lm)


# -----------------------------
# Suggestions
# -----------------------------
def get_suggestions(fault):
    return {
        "Good posture": ["Maintain current form"],
        "Hips sagging": ["Engage core", "Keep body aligned"],
        "Incomplete pushup": ["Lower chest more", "Control movement"],
    }.get(fault, ["Perform controlled movements"])


# -----------------------------
# ✅ SINGLE ENTRY POINT
# -----------------------------
# def analyze_exercise_video(video_path, exercise_name):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
        for chunk in video_file.chunks():
            tmp.write(chunk)
        video_path = tmp.name

    cap = cv2.VideoCapture(video_path)
    pose = mp_pose.Pose()

    total_frames = 0
    improper_frames = 0
    fault_counter = {}

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        total_frames += 1
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(image)

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark
            result = evaluate_posture(exercise_name, lm)

            if result["risk"] > 40:
                improper_frames += 1
                fault_counter[result["fault"]] = fault_counter.get(result["fault"], 0) + 1

    cap.release()
    pose.close()
    os.remove(video_path)

    if total_frames == 0:
        return {
            "exercise": exercise_name,
            "risk_percent": 0,
            "fault": "No pose detected",
            "suggestions": ["Ensure full body is visible"]
        }

    risk_percent = int((improper_frames / total_frames) * 100)
    final_fault = max(fault_counter, key=fault_counter.get) if fault_counter else "Good posture"

    return {
        "exercise": exercise_name,
        "risk_percent": risk_percent,
        "fault": final_fault,
        "suggestions": get_suggestions(final_fault),
        "status": "analysis complete"
    }

def analyze_video(video_path, exercise_name):
    cap = cv2.VideoCapture(video_path)
    pose = mp_pose.Pose()

    total_frames = 0
    improper_frames = 0
    fault_counter = {}

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        total_frames += 1
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(image)

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark
            result = evaluate_posture(exercise_name, lm)

            if result["risk"] > 40:
                improper_frames += 1
                fault_counter[result["fault"]] = fault_counter.get(result["fault"], 0) + 1

    cap.release()
    pose.close()

    # ✅ SAFE DELETE
    if os.path.exists(video_path):
        os.remove(video_path)

    if total_frames == 0:
        return {
            "exercise": exercise_name,
            "risk_percent": 0,
            "fault": "No pose detected",
            "suggestions": ["Ensure full body is visible"]
        }

    risk_percent = int((improper_frames / total_frames) * 100)
    final_fault = max(fault_counter, key=fault_counter.get) if fault_counter else "Good posture"

    return {
        "exercise": exercise_name,
        "risk_percent": risk_percent,
        "fault": final_fault,
        "suggestions": get_suggestions(final_fault),
        "status": "analysis complete"
    }

    cap = cv2.VideoCapture(video_path)
    pose = mp_pose.Pose()

    total_frames = 0
    improper_frames = 0
    fault_counter = {}

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        total_frames += 1
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(image)

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark
            result = evaluate_posture(exercise_name, lm)

            if result["risk"] > 40:
                improper_frames += 1
                fault_counter[result["fault"]] = fault_counter.get(result["fault"], 0) + 1

    cap.release()
    pose.close()
    os.remove(video_path)

    if total_frames == 0:
        return {
            "exercise": exercise_name,
            "risk_percent": 0,
            "fault": "No pose detected",
            "suggestions": ["Ensure full body is visible"]
        }

    risk_percent = int((improper_frames / total_frames) * 100)
    final_fault = max(fault_counter, key=fault_counter.get) if fault_counter else "Good posture"

    return {
        "exercise": exercise_name,
        "risk_percent": risk_percent,
        "fault": final_fault,
        "suggestions": get_suggestions(final_fault),
        "status": "analysis complete"
    }
