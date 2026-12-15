"""Image-only Track B adapter for the pinned SAM-TTA runner."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from .inference import UnlabeledCase, load_unlabeled_manifest
from .prompts import transform_prompt_to_sam_canvas


@dataclass(frozen=True)
class PreparedTrackBCase:
    """One image-only model input with transformed prompt coordinates."""

    case_id: str
    group_id: str
    image: Any
    prompt_kind: str
    prompt_source: str
    prompt_coordinates: tuple[float, ...]
    image_size: tuple[int, int]

    def to_sam_prompt(self, *, device: Any = None) -> Any:
        """Convert the prepared prompt to the tensor shape expected by Model.decode."""
        import torch

        coords = torch.tensor(
            self.prompt_coordinates, dtype=torch.float32, device=device
        )
        if self.prompt_kind == "box":
            return coords.unsqueeze(0)
        if self.prompt_kind == "point":
            point_coords = coords.reshape(1, 1, 2)
            point_labels = torch.ones((1, 1), dtype=torch.int64, device=device)
            return point_coords, point_labels
        raise ValueError(f"unsupported prompt kind: {self.prompt_kind}")


class TrackBManifestDataset:
    """Load only images and frozen prompts; this adapter has no mask reader."""

    def __init__(
        self,
        manifest_path: str | Path,
        image_root: str | Path,
        *,
        image_loader: Callable[[Path], Any],
        image_transform: Callable[[Any], Any],
        target_size: int,
    ) -> None:
        self.cases = load_unlabeled_manifest(manifest_path)
        self.image_root = Path(image_root).resolve()
        if not callable(image_loader) or not callable(image_transform):
            raise TypeError("image_loader and image_transform must be callable")
        self.image_loader = image_loader
        self.image_transform = image_transform
        self.target_size = target_size
        if type(target_size) is not int or target_size <= 0:
            raise ValueError("target_size must be a positive integer")

    def __len__(self) -> int:
        return len(self.cases)

    def __getitem__(self, index: int) -> PreparedTrackBCase:
        case: UnlabeledCase = self.cases[index]
        image_path = (self.image_root / str(case.image)).resolve()
        try:
            image_path.relative_to(self.image_root)
        except ValueError as exc:
            raise ValueError(f"image path escapes image root for case {case.case_id}") from exc

        image = self.image_loader(image_path)
        if image is None or not hasattr(image, "shape") or len(image.shape) < 2:
            raise ValueError(f"image loader returned invalid pixels for case {case.case_id}")
        if len(image.shape) != 3 or int(image.shape[2]) != 3:
            raise ValueError(
                f"image loader must return an HWC three-channel image for case {case.case_id}"
            )
        height, width = int(image.shape[0]), int(image.shape[1])
        if case.image_size != (width, height):
            raise ValueError(
                f"image dimensions mismatch for case {case.case_id}: "
                f"manifest={case.image_size}, actual={(width, height)}"
            )

        prompt_coordinates = transform_prompt_to_sam_canvas(
            case.prompt, case.image_size, self.target_size
        )
        transformed_image = self.image_transform(image)
        if transformed_image is None:
            raise ValueError(f"image transform returned no tensor for case {case.case_id}")
        transformed_shape = getattr(transformed_image, "shape", None)
        if transformed_shape is not None and (
            len(transformed_shape) != 3
            or int(transformed_shape[0]) != 3
            or tuple(int(value) for value in transformed_shape[-2:])
            != (self.target_size, self.target_size)
        ):
            raise ValueError(
                f"image transform must return [3, {self.target_size}, {self.target_size}] "
                f"for case {case.case_id}"
            )

        return PreparedTrackBCase(
            case_id=case.case_id,
            group_id=case.group_id,
            image=transformed_image,
            prompt_kind=case.prompt.kind,
            prompt_source=case.prompt.source,
            prompt_coordinates=prompt_coordinates,
            image_size=case.image_size,
        )
