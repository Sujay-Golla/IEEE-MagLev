"""Field models for large Halbach movers (Jansen 2008, Kuijpers 2023).

* ``PlanarField`` - the exact mover field sampled once on the coil planes (level mover,
  fixed gap), then interpolated. ~1000x faster than Magpylib per pose for big arrays.
* ``FirstHarmonic`` - the infinite-array first-harmonic model that Jansen's controller
  (and Kuijpers' optimiser) uses, fitted to the real magnets.
* ``wrench_matrix`` - K for a level mover from any of these field functions.
"""

from __future__ import annotations

import time
from pathlib import Path

import magpylib as magpy
import numpy as np

from .config import config_hash


class PlanarField:
    """The mover's field sampled once on the coil filament planes (mover level, fixed
    gap), bilinear interpolation in x, y. ~1000x faster than asking Magpylib each pose
    for a 341-magnet array; error well below 0.1 % on a 1 mm grid."""

    def __init__(self, system, step_mm: float, cache: Path):
        self.gap = system.gap
        self.zs = np.unique(np.round(system.coil.seg_mid[:, 2], 12)) - self.gap  # mover frame
        half = max(system.mover.footprint) / 2 + 0.05
        n = int(np.ceil(half / (step_mm * 1e-3)))
        self.dx = step_mm * 1e-3
        self.x0 = -n * self.dx
        self.nx = 2 * n + 1
        zkey = "_".join(f"{z * 1e6:.0f}" for z in self.zs)  # field depends on mover + planes only
        key = f"{config_hash(system.cfg, ('mover',))}_{zkey}_{step_mm}"
        f = cache / f"field_{key}.npz"
        if f.exists():
            self.B = np.load(f)["B"]
        else:
            xs = self.x0 + np.arange(self.nx) * self.dx
            X, Y = np.meshgrid(xs, xs, indexing="ij")
            src = system.mover.sources(np.zeros(6))
            B = np.empty((len(self.zs), self.nx, self.nx, 3))
            t = time.time()
            for k, z in enumerate(self.zs):
                pts = np.column_stack([X.ravel(), Y.ravel(), np.full(X.size, z)])
                out = np.empty((len(pts), 3))
                for s in range(0, len(pts), 4000):
                    out[s : s + 4000] = magpy.getB(src, pts[s : s + 4000], sumup=True)
                B[k] = out.reshape(self.nx, self.nx, 3)
                print(f"  field plane {k + 1}/{len(self.zs)} done ({time.time() - t:.0f} s)")
            self.B = B
            cache.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(f, B=B)

    def __call__(self, local: np.ndarray) -> np.ndarray:
        k = np.abs(local[:, 2:3] - self.zs[None]).argmin(1)
        fx = (local[:, 0] - self.x0) / self.dx
        fy = (local[:, 1] - self.x0) / self.dx
        inside = (fx >= 0) & (fx <= self.nx - 1) & (fy >= 0) & (fy <= self.nx - 1)
        i = np.clip(fx.astype(int), 0, self.nx - 2)
        j = np.clip(fy.astype(int), 0, self.nx - 2)
        tx, ty = (fx - i)[:, None], (fy - j)[:, None]
        B = self.B
        out = (B[k, i, j] * (1 - tx) * (1 - ty) + B[k, i + 1, j] * tx * (1 - ty)
               + B[k, i, j + 1] * (1 - tx) * ty + B[k, i + 1, j + 1] * tx * ty)
        out[~inside] = 0
        return out


class FirstHarmonic:
    """Jansen's controller model: infinite 2D Halbach array, first harmonic only.
        Bz = A cos(ax) cos(ay) e^{kz},  Bx = -A/sqrt2 sin(ax) cos(ay) e^{kz},
        By = -A/sqrt2 cos(ax) sin(ay) e^{kz},   a = pi/tau, k = sqrt2 a
    (z < 0 below the magnets). A is fitted to the true field near the array centre."""

    def __init__(self, system, true_field):
        """``true_field``: callable on mover-frame points with a ``zs`` attribute (planes to fit on),
        e.g. a PlanarField. Use ``FirstHarmonic.from_magnets`` to fit straight from the magnets."""
        tau = system.mover.info["pole_pitch"]
        self.a, self.k = np.pi / tau, np.sqrt(2) * np.pi / tau
        g = np.linspace(-tau, tau, 40, endpoint=False)  # exactly one period: harmonics stay orthogonal
        X, Y = np.meshgrid(g, g, indexing="ij")
        pts = np.vstack([np.column_stack([X.ravel(), Y.ravel(), np.full(X.size, z)]) for z in true_field.zs])
        Bt = true_field(pts)
        Bu = self.unit(pts)
        self.A = float(np.sum(Bt * Bu) / np.sum(Bu * Bu))
        res = Bt - self.A * Bu
        self.captured = 1 - float(np.sum(res**2) / np.sum(Bt**2))
        self.peak_Bz_at_gap = abs(self.A) * np.exp(-self.k * system.gap)

    def unit(self, p):
        a, e = self.a, np.exp(self.k * p[:, 2])
        cx, sx, cy, sy = np.cos(a * p[:, 0]), np.sin(a * p[:, 0]), np.cos(a * p[:, 1]), np.sin(a * p[:, 1])
        return np.column_stack([-sx * cy / np.sqrt(2) * e, -cx * sy / np.sqrt(2) * e, cx * cy * e])

    def __call__(self, local):
        return self.A * self.unit(local)

    @classmethod
    def from_magnets(cls, system):
        """Fit on the coil filament planes directly with Magpylib (no field grid needed).
        Use a mover of >= 5x5 poles so the centre is free of edge effects."""
        src = system.mover.sources(np.zeros(6))

        def field(pts):
            return magpy.getB(src, pts, sumup=True)

        field.zs = np.unique(np.round(system.coil.seg_mid[:, 2], 12)) - system.gap
        return cls(system, field)


def wrench_matrix(system, field, xy, coils) -> np.ndarray:
    """K (6 x len(coils)) for a level mover at (x, y, gap) using any field function."""
    origin = np.array([xy[0], xy[1], system.gap])
    mids, dls = system.seg_mid[coils], system.seg_dl[coils]
    A, S = mids.shape[:2]
    B = field((mids.reshape(-1, 3) - origin)).reshape(A, S, 3)
    dF = np.cross(dls, B)
    com = origin + system.mover.com
    dT = np.cross(mids - com, dF)
    return -np.concatenate([dF.sum(1), dT.sum(1)], axis=1).T
