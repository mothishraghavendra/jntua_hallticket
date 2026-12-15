from io import BytesIO
import warnings
from PIL import Image, ImageOps
from core.config import MAX_IMAGE_PIXELS
from schema.hallticket import PhotoOptions


def _open_photo(raw_image_bytes: bytes) -> Image.Image:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", Image.DecompressionBombWarning)
        try:
            return Image.open(BytesIO(raw_image_bytes))
        except (Image.DecompressionBombError, Image.UnidentifiedImageError) as exc:
            raise ValueError("Photo is invalid or exceeds the supported dimensions.") from exc


def prepare_photo_bytes(
    raw_image_bytes: bytes,
    target_width: int,
    target_height: int,
    options: PhotoOptions,
) -> bytes:
    max_width = max(target_width * 2, target_width)
    max_height = max(target_height * 2, target_height)
    with _open_photo(raw_image_bytes) as source:
        width, height = source.size
        if width * height > MAX_IMAGE_PIXELS:
            raise ValueError(
                f"Photo dimensions exceed the {MAX_IMAGE_PIXELS:,}-pixel limit."
            )
        source.draft("RGB", (max_width, max_height))
        image = ImageOps.exif_transpose(source)

        if image is not source:
            source.close()

        try:
            has_alpha = image.mode in {"RGBA", "LA"} or "transparency" in image.info
            image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
            converted = image.convert("RGBA" if has_alpha else "RGB")
            if converted is not image:
                image.close()
            image = converted

            if options.zoom_out > 0:
                orig_w, orig_h = image.size
                pad_x = int(orig_w * options.zoom_out)
                pad_y = int(orig_h * options.zoom_out)
                padding_color = (
                    (255, 255, 255, 255)
                    if options.white_background
                    else (255, 255, 255, 0)
                ) if has_alpha else (255, 255, 255)
                expanded = ImageOps.expand(
                    image,
                    border=(pad_x, pad_y, pad_x, pad_y),
                    fill=padding_color,
                )
                image.close()
                image = expanded

            if options.zoom_in > 0:
                w, h = image.size
                crop_x = int(w * options.zoom_in)
                crop_y = int(h * options.zoom_in)
                left, top, right, bottom = crop_x, crop_y, w - crop_x, h - crop_y
                if right <= left or bottom <= top:
                    raise ValueError("zoom_in is too large for the image dimensions.")
                cropped = image.crop((left, top, right, bottom))
                image.close()
                image = cropped

            fitted = ImageOps.fit(
                image,
                (target_width, target_height),
                method=Image.Resampling.LANCZOS,
                centering=(0.5, 0.35),
            )
            image.close()
            try:
                buffer = BytesIO()
                fitted.save(buffer, format="PNG")
                return buffer.getvalue()
            finally:
                fitted.close()
        finally:
            image.close()