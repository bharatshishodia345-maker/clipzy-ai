from django.db import models
from .video import Video

class Clip(models.Model):
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name="clips")
    clip_number = models.IntegerField()
    title = models.CharField(max_length=255, blank=True, null=True)
    hashtags = models.JSONField(default=list, blank=True)
    start_time = models.FloatField()
    end_time = models.FloatField()
    file = models.FileField(upload_to="clips/")
    ai_score = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.video.title} - Clip {self.clip_number}"


class Thumbnail(models.Model):
    video = models.OneToOneField(Video, on_delete=models.CASCADE, null=True, blank=True, related_name="video_thumbnail")
    clip = models.OneToOneField(Clip, on_delete=models.CASCADE, null=True, blank=True, related_name="clip_thumbnail")
    image = models.ImageField(upload_to="thumbnails/")
    created_at = models.DateTimeField(auto_now_add=True)


class Transcript(models.Model):
    video = models.OneToOneField(Video, on_delete=models.CASCADE, related_name="transcript_obj")
    full_text = models.TextField()
    segments = models.JSONField(default=list, blank=True)
    highlights = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
