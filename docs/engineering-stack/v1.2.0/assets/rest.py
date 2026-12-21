"""Optional local REST adapter; use loopback, not a public endpoint."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from kernel import beam_udl
app = FastAPI(title="NEXUS AEC reference", version="1.2.0")
class BeamInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)
    L_mm: float = Field(gt=0)
    q_N_per_mm: float = Field(ge=0)
    E_MPa: float = Field(gt=0)
    I_mm4: float = Field(gt=0)
@app.post("/v1/reference/beam-udl")
def reference_beam_udl(data: BeamInput) -> dict:
    try:
        return beam_udl(**data.model_dump())
    except (ValueError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
