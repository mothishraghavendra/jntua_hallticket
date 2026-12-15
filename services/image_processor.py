from io import BytesIO
from PIL import Image, ImageOps
from schema.hallticket import PhotoOptions


def prepare_photo_bytes(
    raw_image_bytes: bytes,
    target_width: int,
    target_height: int,
    options: PhotoOptions,
) -> bytes:
    image = Image.open(BytesIO(raw_image_bytes))
    if image.mode != "RGBA":
        image = image.convert("RGBA")

    if options.zoom_out > 0:
        orig_w, orig_h = image.size
        pad_x = int(orig_w * options.zoom_out)
        pad_y = int(orig_h * options.zoom_out)
        padding_color = (255, 255, 255, 255) if options.white_background else (255, 255, 255, 0)
        image = ImageOps.expand(image, border=(pad_x, pad_y, pad_x, pad_y), fill=padding_color)

    if options.zoom_in > 0:
        w, h = image.size
        crop_x = int(w * options.zoom_in)
        crop_y = int(h * options.zoom_in)
        left, top, right, bottom = crop_x, crop_y, w - crop_x, h - crop_y
        if right <= left or bottom <= top:
            raise ValueError("zoom_in is too large for the image dimensions.")
        image = image.crop((left, top, right, bottom))

    fitted = ImageOps.fit(
        image,
        (target_width, target_height),
        method=Image.Resampling.LANCZOS,
        centering=(0.5, 0.35),
    )

    buffer = BytesIO()
    fitted.save(buffer, format="PNG")
    return buffer.getvalue()