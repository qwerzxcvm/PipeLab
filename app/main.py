from statistics import mean
from typing import Dict, List, Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="PipeLab API", version="0.1.0")


class ProcessData(BaseModel):
    zone_temp_c: List[float] = Field(..., min_length=1)
    screw_speed_rpm: float = Field(..., gt=0)
    vacuum_kpa: float
    haul_off_speed_mpm: float = Field(..., gt=0)


class TestData(BaseModel):
    ring_stiffness_kn_m2: float = Field(..., ge=0)
    hydrostatic_test_h: float = Field(..., ge=0)
    impact_pass_rate: float = Field(..., ge=0, le=1)
    wall_thickness_mm: float = Field(..., gt=0)
    target_wall_thickness_mm: float = Field(..., gt=0)


class TrialIn(BaseModel):
    material_code: str = Field(..., min_length=1)
    process: ProcessData
    tests: TestData


class TrialOut(TrialIn):
    id: int
    verdict: Literal["pass", "review", "fail"]
    score: float
    notes: List[str]


TRIALS: List[TrialOut] = []


def evaluate_trial(trial: TrialIn) -> Dict:
    notes: List[str] = []
    score = 100.0

    avg_temp = mean(trial.process.zone_temp_c)
    if not 180 <= avg_temp <= 210:
        score -= 20
        notes.append("平均温区温度超出建议窗口(180~210℃)")

    thickness_err_ratio = abs(
        trial.tests.wall_thickness_mm - trial.tests.target_wall_thickness_mm
    ) / trial.tests.target_wall_thickness_mm
    if thickness_err_ratio > 0.03:
        score -= 25
        notes.append("壁厚偏差超过3%")

    if trial.tests.ring_stiffness_kn_m2 < 8.0:
        score -= 25
        notes.append("环刚度低于8.0 kN/m²")

    if trial.tests.hydrostatic_test_h < 165:
        score -= 20
        notes.append("静液压时间低于165h")

    if trial.tests.impact_pass_rate < 0.9:
        score -= 15
        notes.append("冲击通过率低于90%")

    if score >= 85:
        verdict: Literal["pass", "review", "fail"] = "pass"
    elif score >= 65:
        verdict = "review"
    else:
        verdict = "fail"

    if not notes:
        notes.append("工艺和性能均在建议范围内")

    return {"score": round(score, 2), "verdict": verdict, "notes": notes}


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/trials", response_model=TrialOut)
def create_trial(payload: TrialIn) -> TrialOut:
    result = evaluate_trial(payload)
    new_trial = TrialOut(
        id=len(TRIALS) + 1,
        **payload.model_dump(),
        **result,
    )
    TRIALS.append(new_trial)
    return new_trial


@app.get("/trials", response_model=List[TrialOut])
def list_trials() -> List[TrialOut]:
    return TRIALS


@app.get("/trials/{trial_id}", response_model=TrialOut)
def get_trial(trial_id: int) -> TrialOut:
    for trial in TRIALS:
        if trial.id == trial_id:
            return trial
    raise HTTPException(status_code=404, detail="Trial not found")


@app.get("/stats")
def stats() -> Dict:
    total = len(TRIALS)
    if total == 0:
        return {
            "total_trials": 0,
            "pass_rate": 0,
            "review_rate": 0,
            "fail_rate": 0,
        }

    passes = sum(1 for t in TRIALS if t.verdict == "pass")
    reviews = sum(1 for t in TRIALS if t.verdict == "review")
    fails = sum(1 for t in TRIALS if t.verdict == "fail")

    return {
        "total_trials": total,
        "pass_rate": round(passes / total, 4),
        "review_rate": round(reviews / total, 4),
        "fail_rate": round(fails / total, 4),
    }
