import yt_dlp
import sys

url = 'https://youtu.be/4RFUlqADIfs?si=1eKlNiTt4awFDhbZ'
ydl_opts = {
    'format': 'mp4',
    'quiet': False
}

try:
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        print("Success!")
except Exception as e:
    print(f"Error: {e}")
