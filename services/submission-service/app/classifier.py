"""Rule-based photo classifier (replace with ML model in production)."""

from io import BytesIO

from PIL import Image


def classify_photo(image_bytes: bytes) -> dict:
    img = Image.open(BytesIO(image_bytes))
    width, height = img.size
    mode = img.mode
    aspect = width / height if height else 1.0

    if width < 200 or height < 200:
        label = "low_resolution"
        confidence = 0.85
    elif aspect > 1.4:
        label = "landscape_portrait"
        confidence = 0.78
    elif aspect < 0.7:
        label = "portrait_orientation"
        confidence = 0.82
    elif mode in ("RGBA", "LA") or (mode == "P" and "transparency" in img.info):
        label = "graphic_or_transparent"
        confidence = 0.71
    else:
        label = "standard_profile"
        confidence = 0.88

    return {
        "label": label,
        "confidence": confidence,
        "details": {
            "width": width,
            "height": height,
            "mode": mode,
            "aspect_ratio": round(aspect, 3),
            "engine": "heuristic-v1",
        },
    }
