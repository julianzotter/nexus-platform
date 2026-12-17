"""Synthetic simply supported beam reference. Not a normative design tool."""
from hashlib import sha256
import json
from math import isfinite
from typing import Annotated, Literal
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

Positive = Annotated[float, Field(gt=0, allow_inf_nan=False)]
Nonnegative = Annotated[float, Field(ge=0, allow_inf_nan=False)]
Finite = Annotated[float, Field(allow_inf_nan=False)]
Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]

class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

class BeamInput(StrictModel):
    length_mm: Positive
    load_N_per_mm: Nonnegative
    E_MPa: Positive
    I_mm4: Positive

class BeamResult(StrictModel):
    method: Literal["EB_SIMPLE_UDL_V1"] = "EB_SIMPLE_UDL_V1"
    input_sha256: Digest
    reaction_left_N: Nonnegative
    reaction_right_N: Nonnegative
    moment_mid_Nmm: Nonnegative
    deflection_mid_mm: Nonnegative
    equilibrium_residual_N: Finite
    release: Literal["REFERENCE_ONLY"] = "REFERENCE_ONLY"

class ErrorResult(StrictModel):
    code: Literal["INVALID_INPUT", "NUMERIC_RANGE"]
    message: str

class NumericRangeError(ValueError):
    pass

def solve_beam(data: BeamInput) -> BeamResult:
    """Linear elastic Euler-Bernoulli reference, downward UDL, ideal pins."""
    data = BeamInput.model_validate(data.model_dump())
    L, q, E, I = data.length_mm, data.load_N_per_mm, data.E_MPa, data.I_mm4
    try:
        total = q * L
        R = total / 2.0
        M = q * L**2 / 8.0
        w = 5.0 * q * L**4 / (384.0 * E * I)
        residual = 2.0 * R - total
    except (OverflowError, ZeroDivisionError) as exc:
        raise NumericRangeError("Unsupported numerical range.") from exc
    if not all(map(isfinite, (total, R, M, w, residual))):
        raise NumericRangeError("Unsupported numerical range.")
    if q > 0 and min(R, M, w) <= 0:
        raise NumericRangeError("Unsupported numerical range.")
    canonical = json.dumps(data.model_dump(), sort_keys=True,
                           separators=(",", ":"), allow_nan=False).encode("utf-8")
    return BeamResult(input_sha256=sha256(canonical).hexdigest(),
                      reaction_left_N=R, reaction_right_N=R,
                      moment_mid_Nmm=M, deflection_mid_mm=w,
                      equilibrium_residual_N=residual)

app = FastAPI(title="AEC synthetic reference action", version="1.0.0")

@app.exception_handler(RequestValidationError)
async def invalid_input(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content=ErrorResult(
        code="INVALID_INPUT", message="Request schema validation failed.").model_dump())

@app.exception_handler(NumericRangeError)
async def numeric_range(request: Request, exc: NumericRangeError):
    return JSONResponse(status_code=422, content=ErrorResult(
        code="NUMERIC_RANGE", message="Unsupported numerical range.").model_dump())

@app.post("/v1/reference/beam", operation_id="solve_reference_beam",
          response_model=BeamResult, responses={422: {"model": ErrorResult}})
def reference_beam(data: BeamInput) -> BeamResult:
    return solve_beam(data)
