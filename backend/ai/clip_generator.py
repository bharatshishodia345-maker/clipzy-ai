import os
import subprocess


def generate_clip(video_path, start, end, output_path):

    duration = end - start

    os.makedirs(
        os.path.dirname(output_path),
        exist_ok=True
    )

    command = [

        "ffmpeg",

        "-y",

        "-i",
        video_path,

        "-ss",
        str(start),

        "-t",
        str(duration),

        "-c:v",
        "libx264",

        "-c:a",
        "aac",

        output_path

    ]

    subprocess.run(
        command,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    return output_path