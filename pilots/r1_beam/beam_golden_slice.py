"""R1 Golden Slice: simply supported beam, central point load; mechanics only.

NOT an EC5 design verification. All inputs in SI units.
"""
from dataclasses import dataclass, asdict
import json


@dataclass(frozen=True)
class BeamInput:
    span_m: float
    point_load_kn: float
    source_id: str


@dataclass(frozen=True)
class BeamResult:
    reaction_a_kn: float
    reaction_b_kn: float
    moment_max_kn_m: float
    force_residual_kn: float
    moment_residual_kn_m: float
    source_id: str
    verification_status: str


def analyze_beam(model: BeamInput) -> BeamResult:
    """Linear static equilibrium; no self-weight, no safety factors."""
    if not (0 < model.span_m < 1e6 and 0 <= model.point_load_kn < 1e9):
        raise ValueError("Invalid span or load")
    if not model.source_id.strip():
        raise ValueError("source_id required")
    reaction = model.point_load_kn / 2.0
    moment = model.point_load_kn * model.span_m / 4.0
    force_residual = 2.0 * reaction - model.point_load_kn
    moment_residual = reaction * model.span_m - model.point_load_kn * model.span_m / 2
    status = "EQUILIBRIUM_PASS" if abs(force_residual) <= 1e-9 and abs(moment_residual) <= 1e-9 else "EQUILIBRIUM_FAIL"
    return BeamResult(reaction, reaction, moment, force_residual, moment_residual, model.source_id, status)


def serialize(result: BeamResult) -> str:
    return json.dumps(asdict(result), sort_keys=True, allow_nan=False)


if __name__ == "__main__":
    print(serialize(analyze_beam(BeamInput(4.0, 10.0, "synthetic:beam-001"))))
