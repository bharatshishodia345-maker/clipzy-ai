from django.urls import path

from .views import ProcessVideoURL
from drf_yasg.utils import swagger_auto_schema

from .views import (
    VideoUploadAPIView,
    MyVideosAPIView,
    DashboardStatsAPIView,
    DeleteVideoAPIView,
    VideoDetailAPIView,
    ProcessVideoURL,
    DownloadClipAPIView,
    DeleteProcessedVideoAPIView,
)

urlpatterns = [
    path("upload/", VideoUploadAPIView.as_view(), name="video-upload"),
    path(
        "upload/",
        VideoUploadAPIView.as_view(),
        name="video-upload",
        
    ),

    path(
        "my-videos/",
        MyVideosAPIView.as_view(),
        name="my-videos",
    ),
    path(
    "dashboard-stats/",
    DashboardStatsAPIView.as_view(),
    name="dashboard-stats",
),
    
path(
    "delete/<int:pk>/",
    DeleteVideoAPIView.as_view(),
    name="delete-video",
),
path(
    
    "process-link/",
    
    ProcessVideoURL.as_view()
),
path(
    "<int:id>/",
    VideoDetailAPIView.as_view()
),
path(
    "download/<int:video_id>/<int:clip_number>/",
    DownloadClipAPIView.as_view(),
    name="download-clip",
),
path(

    "cleanup/<int:video_id>/",

    DeleteProcessedVideoAPIView.as_view(),

    name="cleanup-video",

),
]

