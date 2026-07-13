from django.conf import settings
from django.db import models


class Video(models.Model):
    STATUS_CHOICES = [
        ("UPLOADED", "Uploaded"),
        ("DOWNLOADING", "Downloading"),
        ("EXTRACTING_AUDIO", "Extracting Audio"),
        ("GENERATING_TRANSCRIPT", "Generating Transcript"),
        ("DETECTING_HIGHLIGHTS", "Detecting Highlights"),
        ("GENERATING_CLIPS", "Generating Clips"),
        ("GENERATING_THUMBNAIL", "Generating Thumbnail"),
        ("PROCESSING", "Processing"),
        ("COMPLETED", "Completed"),
        ("FAILED", "Failed"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="videos"
    )

    title = models.CharField(max_length=255)

    original_video = models.FileField(upload_to="videos/original/")

    duration = models.FloatField(default=0)
    file_size = models.BigIntegerField(default=0)

    # AI Metadata
    ai_summary = models.TextField(blank=True, null=True)
    ai_title = models.CharField(max_length=255, blank=True, null=True)
    ai_hashtags = models.JSONField(default=list, blank=True, null=True)

    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="UPLOADED")

    progress = models.IntegerField(default=0)
    processing_message = models.CharField(max_length=255, blank=True, null=True)
    processing_started_at = models.DateTimeField(blank=True, null=True)
    processing_completed_at = models.DateTimeField(blank=True, null=True)
    estimated_time = models.CharField(max_length=50, blank=True, null=True)
    processing_stage = models.CharField(max_length=100, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
