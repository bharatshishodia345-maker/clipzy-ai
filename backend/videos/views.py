from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema
from rest_framework.parsers import MultiPartParser, FormParser
from drf_yasg.utils import swagger_auto_schema
from rest_framework.generics import DestroyAPIView
from .tasks import process_video

import shutil

from django.http import FileResponse
from django.shortcuts import get_object_or_404


from drf_yasg import openapi
from rest_framework.generics import ListAPIView
from .models import Video
from .serializers import (
    VideoUploadSerializer,
    VideoDetailSerializer,
    VideoURLSerializer,
)
import yt_dlp
import os
from django.core.files import File


class VideoUploadAPIView(APIView):
    permission_classes = [IsAuthenticated]
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    @swagger_auto_schema(
        operation_description="Upload a video",
        manual_parameters=[
            openapi.Parameter(
                "title",
                openapi.IN_FORM,
                description="Video Title",
                type=openapi.TYPE_STRING,
                required=True,
            ),
            openapi.Parameter(
                "original_video",
                openapi.IN_FORM,
                description="Video File",
                type=openapi.TYPE_FILE,
                required=True,
            ),
        ],
    )
    @extend_schema(
        request=VideoUploadSerializer,
        responses=VideoUploadSerializer,
    )
    def post(self, request):

        serializer = VideoUploadSerializer(data=request.data)

        if serializer.is_valid():

            video = serializer.save(user=request.user)
            process_video.delay(video.id)

            return Response(
                {
                    "success": True,
                    "message": "Video uploaded successfully.",
                    "data": {
                        "id": video.id,
                        "title": video.title,
                        "status": video.status,
                    },
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(
            {
                "success": False,
                "errors": serializer.errors,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )


class MyVideosAPIView(ListAPIView):
    serializer_class = VideoUploadSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Video.objects.filter(user=self.request.user).order_by("-created_at")


class DeleteVideoAPIView(DestroyAPIView):

    permission_classes = [IsAuthenticated]

    serializer_class = VideoUploadSerializer

    def get_queryset(self):

        return Video.objects.filter(user=self.request.user)


class DashboardStatsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        uploaded = Video.objects.filter(user=request.user).count()

        processing = Video.objects.filter(
            user=request.user, status="PROCESSING"
        ).count()

        completed = Video.objects.filter(user=request.user, status="COMPLETED").count()

        return Response(
            {"uploaded": uploaded, "processing": processing, "completed": completed}
        )


class ProcessVideoURL(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=VideoURLSerializer,
        responses={200: VideoURLSerializer},
    )
    def post(self, request):

        serializer = VideoURLSerializer(data=request.data)

        if serializer.is_valid():

            title = serializer.validated_data["title"]
            url = serializer.validated_data["url"]

            video = Video.objects.create(
                user=request.user,
                title=title,
                status="DOWNLOADING",
                progress=0,
                processing_stage="Downloading YouTube Video",
            )

            from .tasks import download_and_process_video

            download_and_process_video.delay(video.id, url)

            return Response({"message": "Video Download Started", "video_id": video.id})

        return Response(serializer.errors, status=400)


class VideoDetailAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, id):

        try:

            video = Video.objects.get(id=id, user=request.user)

        except Video.DoesNotExist:

            return Response({"error": "Video Not Found"}, status=404)

        serializer = VideoDetailSerializer(video)

        return Response(serializer.data)


class DownloadClipAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, video_id, clip_number):

        video = get_object_or_404(Video, id=video_id, user=request.user)

        clip_path = os.path.join(
            "media", "clips", f"video_{video.id}", f"clip_{clip_number}.mp4"
        )

        if not os.path.exists(clip_path):

            return Response({"error": "Clip Not Found"}, status=404)

        return FileResponse(
            open(clip_path, "rb"),
            as_attachment=True,
            filename=f"clip_{clip_number}.mp4",
        )


class DeleteProcessedVideoAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def delete(self, request, video_id):

        video = Video.objects.get(id=video_id, user=request.user)

        # Delete original video

        if video.original_video:

            if os.path.exists(video.original_video.path):

                os.remove(video.original_video.path)

        # Delete thumbnail

        
        # Delete Clips Folder

        clips_folder = os.path.join("media", "clips", f"video_{video.id}")

        if os.path.exists(clips_folder):

            shutil.rmtree(clips_folder)

        # Delete Database Entry

        video.delete()

        return Response({"success": True})
