import sys, re

file_path = r'c:\Users\Bharat Thakur\AI-Video-Automation\backend\videos\tasks\pipeline.py'
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Add process_video if it's not already there
if 'def process_video' not in content:
    # Find the start of Open Video phase
    start_idx = content.find('        # =====================================\n        # Open Video & Extract Audio Phase')
    if start_idx != -1:
        end_idx = content.find('    except Video.DoesNotExist:')
        if end_idx != -1:
            processing_logic = content[start_idx:end_idx]
            
            new_task = '''
@shared_task
def process_video(video_id):
    video = None

    try:

        video = Video.objects.get(id=video_id)

        print(f"\\n========== Processing Video : {video.title} ==========")

''' + processing_logic + '''    except Video.DoesNotExist:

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
'''
            with open(file_path, 'a', encoding='utf-8') as f:
                f.write('\n\n' + new_task)
            print('Successfully added process_video')
        else:
            print('Could not find end of try block')
    else:
        print('Could not find Open Video phase')
else:
    print('process_video already exists')
