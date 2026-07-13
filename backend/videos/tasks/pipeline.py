import os
import cv2

from faster_whisper import WhisperModel
from celery import shared_task
from django.core.files import File
from ai.title_generator import generate_title
from ai.hashtag_generator import generate_hashtags

# from ai.description_generator import generate_description
from videos.models import Video, Thumbnail, Transcript, Clip
from ai.highlight_detector import detect_highlights
from ai.clip_generator import generate_clip

# =====================================
# Load Whisper Model Only Once
# =====================================

print("Loading Faster Whisper Model...")

model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=8)

print("Whisper Model Ready.")


# =====================================
# Video Processing Task
# =====================================


@shared_task
def download_and_process_video(video_id, url):
    import yt_dlp
    import os

    video = None

    try:

        video = Video.objects.get(id=video_id)

        video.status = "DOWNLOADING"
        video.progress = 10
        video.processing_stage = "Downloading YouTube Video"
        video.save()

        print(f"\n========== Processing Video : {video.title} ==========")

        # =====================================
        # Download Video
        # =====================================

        download_folder = "media/videos/originals"
        os.makedirs(download_folder, exist_ok=True)
        output_template = os.path.join(download_folder, f"video_{video.id}.%(ext)s")

        ydl_opts = {
            "outtmpl": output_template,
            "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
            "extractor_args": {"youtube": {"player_client": ["web", "android"]}}
        }

        print("Downloading video via yt-dlp...")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)

        with open(filename, "rb") as f:
            video.original_video.save(os.path.basename(filename), File(f), save=True)


        # =====================================
        # Open Video & Extract Audio Phase
        # =====================================
        
        video.status = "EXTRACTING_AUDIO"
        video.progress = 20
        video.processing_stage = "Extracting Audio"
        video.save()

        cap = cv2.VideoCapture(video.original_video.path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        duration = total_frames / fps if fps > 0 else 0
        video.duration = duration
        video.save()
        
        print(f"FPS : {fps}")
        print(f"Frames : {total_frames}")
        print(f"Duration : {duration}")


        # =====================================
        # Generate Transcript
        # =====================================
        video.status = "GENERATING_TRANSCRIPT"
        video.progress = 40
        video.processing_stage = "Generating Transcript"
        video.save()

        print("Generating Transcript...")
        print("Starting Faster Whisper...")

        segments, info = model.transcribe(
            video.original_video.path,
            beam_size=1,
            vad_filter=True,
            condition_on_previous_text=False,
            word_timestamps=False,
            temperature=0,
        )

        full_text = ""
        segment_list = []

        for i, seg in enumerate(segments):
            print(f"Segment {i+1}: {seg.start:.2f} --> {seg.end:.2f}")
            full_text += seg.text + " "
            segment_list.append(
                {"start": float(seg.start), "end": float(seg.end), "text": seg.text}
            )

        transcript, _ = Transcript.objects.get_or_create(video=video)
        transcript.full_text = full_text
        transcript.segments = segment_list
        transcript.save()

        print("Transcript Generated & Saved.")

        # =====================================
        # Detect Highlights
        # =====================================
        video.status = "DETECTING_HIGHLIGHTS"
        video.progress = 60
        video.processing_stage = "Detecting Highlights"
        video.save()

        print("Detecting Highlights...")

        highlights = detect_highlights(segment_list)

        transcript.highlights = highlights
        transcript.save()

        print(f"{len(highlights)} Highlights Found")

        # =====================================
        # Generate Clips
        # =====================================
        video.status = "GENERATING_CLIPS"
        video.progress = 80
        video.processing_stage = "Generating Clips"
        video.save()

        print("Generating Clips...")

        clips_folder = os.path.join("media", "clips", f"video_{video.id}")

        os.makedirs(clips_folder, exist_ok=True)

        generated_clips = []

        for index, highlight in enumerate(highlights):

            start = max(0, int(highlight["start"]))
            end = int(highlight["end"])

            clip_path = os.path.join(clips_folder, f"clip_{index + 1}.mp4")

            generate_clip(video.original_video.path, start, end, clip_path)

            clip = Clip(
                video=video,
                clip_number=index + 1,
                title=generate_title(highlight["text"]),
                hashtags=generate_hashtags(highlight["text"]),
                start_time=start,
                end_time=end,
            )
            with open(clip_path, "rb") as f:
                clip.file.save(f"clip_{index + 1}.mp4", File(f), save=True)

            generated_clips.append(clip)

            print(f"Clip {index + 1} Generated ({start}s - {end}s)")

        print(f"{len(generated_clips)} Clips Generated Successfully.")

        # =====================================
        # Generate Thumbnail
        # =====================================
        video.status = "GENERATING_THUMBNAIL"
        video.progress = 95
        video.processing_stage = "Generating Thumbnail"
        video.save()

        print("Generating Thumbnail...")

        middle_frame = int(total_frames / 2)

        cap.set(cv2.CAP_PROP_POS_FRAMES, middle_frame)

        success, frame = cap.read()

        if success:

            thumbnail_dir = os.path.join("media", "videos", "thumbnails")

            os.makedirs(thumbnail_dir, exist_ok=True)

            thumbnail_path = os.path.join(thumbnail_dir, f"thumb_{video.id}.jpg")

            cv2.imwrite(thumbnail_path, frame)

            with open(thumbnail_path, "rb") as f:

                thumbnail, _ = Thumbnail.objects.get_or_create(video=video)
                thumbnail.image.save(f"thumb_{video.id}.jpg", File(f), save=True)
                
            print("Thumbnail Generated.")

        cap.release()
        
        # =====================================
        # Completed
        # =====================================

        video.status = "COMPLETED"
        video.progress = 100
        video.processing_stage = "Completed"
        video.save()

        print("Video Processing Completed Successfully.")
        print("=============================================\n")

    except Video.DoesNotExist:

        print("Video Not Found.")

    except Exception as e:

        print(f"Processing Error : {e}")

        try:
            if video is not None:
                video.status = "FAILED"
                video.processing_stage = "Failed"
                video.save()
        except Exception:
            pass



@shared_task
def process_video(video_id):
    video = None

    try:

        video = Video.objects.get(id=video_id)

        print(f"\n========== Processing Video : {video.title} ==========")

        # =====================================
        # Open Video & Extract Audio Phase
        # =====================================
        
        video.status = "EXTRACTING_AUDIO"
        video.progress = 20
        video.processing_stage = "Extracting Audio"
        video.save()

        cap = cv2.VideoCapture(video.original_video.path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        duration = total_frames / fps if fps > 0 else 0
        video.duration = duration
        video.save()
        
        print(f"FPS : {fps}")
        print(f"Frames : {total_frames}")
        print(f"Duration : {duration}")


        # =====================================
        # Generate Transcript
        # =====================================
        video.status = "GENERATING_TRANSCRIPT"
        video.progress = 40
        video.processing_stage = "Generating Transcript"
        video.save()

        print("Generating Transcript...")
        print("Starting Faster Whisper...")

        segments, info = model.transcribe(
            video.original_video.path,
            beam_size=1,
            vad_filter=True,
            condition_on_previous_text=False,
            word_timestamps=False,
            temperature=0,
        )

        full_text = ""
        segment_list = []

        for i, seg in enumerate(segments):
            print(f"Segment {i+1}: {seg.start:.2f} --> {seg.end:.2f}")
            full_text += seg.text + " "
            segment_list.append(
                {"start": float(seg.start), "end": float(seg.end), "text": seg.text}
            )

        transcript, _ = Transcript.objects.get_or_create(video=video)
        transcript.full_text = full_text
        transcript.segments = segment_list
        transcript.save()

        print("Transcript Generated & Saved.")

        # =====================================
        # Detect Highlights
        # =====================================
        video.status = "DETECTING_HIGHLIGHTS"
        video.progress = 60
        video.processing_stage = "Detecting Highlights"
        video.save()

        print("Detecting Highlights...")

        highlights = detect_highlights(segment_list)

        transcript.highlights = highlights
        transcript.save()

        print(f"{len(highlights)} Highlights Found")

        # =====================================
        # Generate Clips
        # =====================================
        video.status = "GENERATING_CLIPS"
        video.progress = 80
        video.processing_stage = "Generating Clips"
        video.save()

        print("Generating Clips...")

        clips_folder = os.path.join("media", "clips", f"video_{video.id}")

        os.makedirs(clips_folder, exist_ok=True)

        generated_clips = []

        for index, highlight in enumerate(highlights):

            start = max(0, int(highlight["start"]))
            end = int(highlight["end"])

            clip_path = os.path.join(clips_folder, f"clip_{index + 1}.mp4")

            generate_clip(video.original_video.path, start, end, clip_path)

            clip = Clip(
                video=video,
                clip_number=index + 1,
                title=generate_title(highlight["text"]),
                hashtags=generate_hashtags(highlight["text"]),
                start_time=start,
                end_time=end,
            )
            with open(clip_path, "rb") as f:
                clip.file.save(f"clip_{index + 1}.mp4", File(f), save=True)

            generated_clips.append(clip)

            print(f"Clip {index + 1} Generated ({start}s - {end}s)")

        print(f"{len(generated_clips)} Clips Generated Successfully.")

        # =====================================
        # Generate Thumbnail
        # =====================================
        video.status = "GENERATING_THUMBNAIL"
        video.progress = 95
        video.processing_stage = "Generating Thumbnail"
        video.save()

        print("Generating Thumbnail...")

        middle_frame = int(total_frames / 2)

        cap.set(cv2.CAP_PROP_POS_FRAMES, middle_frame)

        success, frame = cap.read()

        if success:

            thumbnail_dir = os.path.join("media", "videos", "thumbnails")

            os.makedirs(thumbnail_dir, exist_ok=True)

            thumbnail_path = os.path.join(thumbnail_dir, f"thumb_{video.id}.jpg")

            cv2.imwrite(thumbnail_path, frame)

            with open(thumbnail_path, "rb") as f:

                thumbnail, _ = Thumbnail.objects.get_or_create(video=video)
                thumbnail.image.save(f"thumb_{video.id}.jpg", File(f), save=True)
                
            print("Thumbnail Generated.")

        cap.release()
        
        # =====================================
        # Completed
        # =====================================

        video.status = "COMPLETED"
        video.progress = 100
        video.processing_stage = "Completed"
        video.save()

        print("Video Processing Completed Successfully.")
        print("=============================================\n")

    except Video.DoesNotExist:

        print("Video Not Found.")

    except Exception as e:

        print(f"Processing Error : {e}")

        try:
            if video is not None:
                video.status = "FAILED"
                video.processing_stage = "Failed"
                video.save()
        except Exception:
            pass
