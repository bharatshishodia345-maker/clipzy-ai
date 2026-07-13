from .pre_filter import quick_score

MIN_CLIP = 20
MAX_CLIP = 45


def detect_highlights(segments):

    highlights = []

    print("Finding Highlights...")

    for seg in segments:

        score = quick_score(seg["text"])

        if score < 3:
            continue

        start = max(0, int(seg["start"]) - 3)
        end = int(seg["end"]) + 8

        duration = end - start

        if duration < MIN_CLIP:
            end = start + MIN_CLIP

        if duration > MAX_CLIP:
            end = start + MAX_CLIP

        highlights.append({

            "start": start,
            "end": end,
            "score": score,
            "text": seg["text"]

        })

    highlights.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    final = []

    for clip in highlights:

        overlap = False

        for existing in final:

            if clip["start"] < existing["end"] and clip["end"] > existing["start"]:
                overlap = True
                break

        if not overlap:
            final.append(clip)

    print(f"{len(final[:10])} Highlights Found.")

    return final[:10]