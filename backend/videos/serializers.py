from rest_framework import serializers
from .models import Video


# ==========================================
# Video Upload Serializer
# ==========================================

class VideoUploadSerializer(serializers.ModelSerializer):

    class Meta:
        model = Video
        fields = [
            "id",
            "title",
            "original_video",
            "duration",
            "status",
            "progress",
            "processing_stage",
            "created_at",
        ]

    def validate_original_video(self, value):

        allowed_extensions = [
            ".mp4",
            ".mov",
            ".avi",
            ".mkv",
        ]

        filename = value.name.lower()

        if not any(filename.endswith(ext) for ext in allowed_extensions):
            raise serializers.ValidationError(
                "Only MP4, MOV, AVI and MKV files are allowed."
            )

        max_size = 2 * 1024 * 1024 * 1024

        if value.size > max_size:
            raise serializers.ValidationError(
                "Maximum upload size is 2GB."
            )

        return value


# ==========================================
# YouTube URL Serializer
# ==========================================

class VideoURLSerializer(serializers.Serializer):

    title = serializers.CharField(max_length=255)

    url = serializers.URLField()


# ==========================================
# Video Detail Serializer
# ==========================================

class VideoDetailSerializer(serializers.ModelSerializer):

    thumbnail = serializers.SerializerMethodField()

    transcript = serializers.SerializerMethodField()

    highlights = serializers.SerializerMethodField()

    clips = serializers.SerializerMethodField()

    class Meta:

        model = Video

        fields = [
            "id",
            "title",
            "status",
            "progress",
            "processing_stage",
            "processing_message",
            "duration",
            "thumbnail",
            "transcript",
            "highlights",
            "clips",
            "created_at",
        ]

    # -----------------------------
    # Thumbnail
    # -----------------------------

    def get_thumbnail(self, obj):

        if hasattr(obj, "video_thumbnail"):

            if obj.video_thumbnail.image:
                return obj.video_thumbnail.image.url

        return None

    # -----------------------------
    # Transcript
    # -----------------------------

    def get_transcript(self, obj):

        if hasattr(obj, "transcript_obj"):
            return obj.transcript_obj.full_text

        return ""

    # -----------------------------
    # Highlights
    # -----------------------------

    def get_highlights(self, obj):

        if hasattr(obj, "transcript_obj"):
            return obj.transcript_obj.highlights

        return []

    # -----------------------------
    # Clips
    # -----------------------------

    def get_clips(self, obj):

        clips = []

        for clip in obj.clips.all():

            clips.append({

                "clip_number": clip.clip_number,

                "title": clip.title,

                "start": clip.start_time,

                "end": clip.end_time,

                "hashtags": clip.hashtags,

                "download_url": f"/api/videos/download/{obj.id}/{clip.clip_number}/"

            })

        return clips