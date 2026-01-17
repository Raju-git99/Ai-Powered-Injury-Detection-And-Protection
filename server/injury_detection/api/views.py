import os
from django.conf import settings

from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.views.decorators.csrf import csrf_exempt
from rest_framework import status
from django.http import JsonResponse, HttpResponse
from datetime import datetime
from pymongo import MongoClient

from .utils.pose_estimator import analyze_video
from .utils.db import analysis_collection


@api_view(['GET'])
def api_home(request):
    return HttpResponse("Welcome to Injury Detection API")


@api_view(['GET'])
def exercises(request):
    return JsonResponse({
        "exercises": [
            "Jumping Squats",
            "Lunges",
            "Pushups",
            "Bridges",
            "Leg Raises",
            "Mountain Climbers"
        ]
    })


# @csrf_exempt
# @api_view(['POST'])
# def analyze_video_api(request):
#     if "video" not in request.FILES:
#         return Response(
#             {"error": "No video uploaded"},
#             status=status.HTTP_400_BAD_REQUEST
#         )

#     video_file = request.FILES["video"]
#     exercise_name = request.POST.get("exercise", "Jumping Squats")

#     result = analyze_video(video_file, exercise_name)

#     analysis_collection.insert_one({
#         **result,
#         "created_at": datetime.utcnow()
#     })

#     return Response(result, status=status.HTTP_200_OK)

@api_view(['GET'])
def analysis_history(request):
    try:
        records = list(
            analysis_collection.find({}, {"_id": 0}).sort("created_at", -1)
        )
        return Response({"count": len(records), "history": records})
    except Exception as e:
        return Response(
            {"error": "MongoDB not connected", "details": str(e)},
            status=500
        )


@csrf_exempt
@api_view(['POST'])
def analyze_video_api(request):
    # 1️⃣ Check video
    if "video" not in request.FILES:
        return Response(
            {"error": "No video uploaded"},
            status=status.HTTP_400_BAD_REQUEST
        )

    # 2️⃣ Check exercise
    exercise_name = request.POST.get("exercise")
    if not exercise_name:
        return Response(
            {"error": "Exercise not provided"},
            status=status.HTTP_400_BAD_REQUEST
        )

    print("Exercise received from frontend:", exercise_name)

    video_file = request.FILES["video"]

    # 🔽 Save video temporarily
    temp_dir = os.path.join(settings.BASE_DIR, "temp_videos")
    os.makedirs(temp_dir, exist_ok=True)

    video_path = os.path.join(temp_dir, video_file.name)

    with open(video_path, "wb+") as destination:
        for chunk in video_file.chunks():
            destination.write(chunk)

    # 🔽 Analyze
    result = analyze_video(video_path, exercise_name)

    # 🔽 Save to MongoDB Atlas
    try:
        analysis_collection.insert_one({
            **result,
            "exercise": exercise_name,
            "created_at": datetime.utcnow()
        })
    except Exception as e:
        print("MongoDB error:", e)

    return Response(result, status=status.HTTP_200_OK)

