"""Prompt coordinate transforms for the pinned SAM ResizeLongestSide + pad path."""

from __future__ import annotations

from typing import Sequence

from .inference import PromptSpec


def transform_prompt_to_sam_canvas(
    prompt: PromptSpec,
    image_size: tuple[int, int],
    target_size: int,
) -> tuple[float, ...]:
    """Map original-image (width, height) coordinates to centered SAM canvas."""
    prompt.validate()
    if (
        not isinstance(image_size, tuple)
        or len(image_size) != 2
        or any(type(value) is not int or value <= 0 for value in image_size)
    ):
        raise ValueError("image_size must be a positive (width, height) integer tuple")
    if type(target_size) is not int or target_size <= 0:
        raise ValueError("target_size must be a positive integer")

    width, height = image_size
    if prompt.kind == "box":
        x1, y1, x2, y2 = prompt.coordinates
        if x2 > width or y2 > height:
            raise ValueError("box prompt coordinates exceed original image bounds")
    else:
        x, y = prompt.coordinates
        if x >= width or y >= height:
            raise ValueError("point prompt coordinates exceed original image bounds")

    scale = target_size / max(height, width)
    resized_height = int(height * scale + 0.5)
    resized_width = int(width * scale + 0.5)
    scale_x = resized_width / width
    scale_y = resized_height / height
    pad_x = (target_size - resized_width) // 2
    pad_y = (target_size - resized_height) // 2

    if prompt.kind == "box":
        return (
            prompt.coordinates[0] * scale_x + pad_x,
            prompt.coordinates[1] * scale_y + pad_y,
            prompt.coordinates[2] * scale_x + pad_x,
            prompt.coordinates[3] * scale_y + pad_y,
        )
    return (
        prompt.coordinates[0] * scale_x + pad_x,
        prompt.coordinates[1] * scale_y + pad_y,
    )
