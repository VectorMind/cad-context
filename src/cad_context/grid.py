"""Shapes described by a distance function on a 3D grid.

A field holds one number per grid point: negative inside the shape, positive
outside, in millimetres. :meth:`Grid.to_mesh` turns a field into the closed mesh
that a ``mesh`` generator returns. The shape itself stays in the model project.

Needs the ``grid`` extra (scikit-image, scipy).
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import reduce
from typing import Any

import numpy as np

from .types import BackendUnavailable

#: Surface level. Just off zero, because fields that meet exactly at zero would
#: give a mesh with touching, non-manifold edges.
LEVEL = 1e-3
#: Field value around the grid, so a part that reaches the edge is still closed.
OUTSIDE = 1.0


@dataclass(frozen=True)
class Grid:
    """A box of evenly spaced points from ``lo`` to at least ``hi``."""

    lo: tuple[float, float, float]
    hi: tuple[float, float, float]
    spacing: float

    def __post_init__(self) -> None:
        values = np.array([*self.lo, *self.hi, self.spacing], dtype=float)
        if values.shape != (7,) or not np.isfinite(values).all():
            raise ValueError("grid needs finite 3D corners and spacing")
        if self.spacing <= 0 or np.any(np.asarray(self.hi) <= np.asarray(self.lo)):
            raise ValueError("grid needs hi above lo and a positive spacing")

    @property
    def shape(self) -> tuple[int, int, int]:
        size = np.asarray(self.hi, float) - np.asarray(self.lo, float)
        return tuple(int(n) for n in np.ceil(size / self.spacing).astype(int) + 1)

    def coords(self) -> list[np.ndarray]:
        """X, Y and Z of every grid point."""
        axes = [
            self.lo[i] + self.spacing * np.arange(n) for i, n in enumerate(self.shape)
        ]
        return np.meshgrid(*axes, indexing="ij")

    def distance(self, mask: np.ndarray) -> np.ndarray:
        """Field of a yes/no mask, accurate to about half a grid step."""
        try:
            from scipy.ndimage import distance_transform_edt
        except ImportError as exc:
            raise _missing(exc) from exc
        return (
            distance_transform_edt(~mask) - distance_transform_edt(mask)
        ) * self.spacing

    def volume(self, field: np.ndarray) -> float:
        """Volume counted on the grid, independent of the triangles."""
        filled = np.clip(0.5 - np.asarray(field) / self.spacing, 0, 1)
        return float(filled.sum(dtype=np.float64) * self.spacing**3)

    def to_mesh(self, field: np.ndarray) -> Any:
        """Closed ``trimesh.Trimesh`` of the field's surface."""
        try:
            from skimage.measure import marching_cubes
        except ImportError as exc:
            raise _missing(exc) from exc
        import trimesh

        if field.shape != self.shape:
            raise ValueError(f"field shape {field.shape} is not grid {self.shape}")
        if not np.isfinite(field).all():
            raise ValueError("field contains values that are not finite")
        if not (field < LEVEL).any():
            raise ValueError("field has no inside: the shape is empty on this grid")
        padded = np.pad(field, 1, constant_values=OUTSIDE).astype(np.float64)
        vertices, faces, _, _ = marching_cubes(
            padded, LEVEL, spacing=(self.spacing,) * 3
        )
        vertices += np.asarray(self.lo) - self.spacing
        mesh = trimesh.Trimesh(vertices, faces[:, ::-1], process=True)
        if mesh.volume < 0:
            mesh.invert()
        return mesh

    def metrics(self, field: np.ndarray, mesh: Any) -> dict[str, Any]:
        """What ``cadcon verify`` compares the exported files with."""
        return {
            "volume": float(mesh.volume),
            "volume_grid": self.volume(field),
            "area": float(mesh.area),
            "bounds_min": mesh.bounds[0].tolist(),
            "bounds_max": mesh.bounds[1].tolist(),
            "grid_spacing": self.spacing,
            "units": "mm",
        }


def union(*fields: np.ndarray) -> np.ndarray:
    return reduce(np.minimum, fields)


def cut(field: np.ndarray, *tools: np.ndarray) -> np.ndarray:
    """``field`` with every tool removed."""
    return np.maximum(field, -union(*tools)) if tools else field


def smooth_union(a: np.ndarray, b: np.ndarray, radius: float) -> np.ndarray:
    """Union with a blend that starts where the fields differ by ``radius``."""
    if radius <= 0:
        raise ValueError("blend radius must be positive")
    share = np.clip(0.5 + 0.5 * (b - a) / radius, 0, 1)
    return b * (1 - share) + a * share - radius * share * (1 - share)


def offset(field: np.ndarray, amount: float) -> np.ndarray:
    """Grow the shape by ``amount``; a negative amount shrinks it."""
    return field - amount


def _missing(exc: ImportError) -> BackendUnavailable:
    return BackendUnavailable(f"run `uv sync --extra grid` first: {exc}")
