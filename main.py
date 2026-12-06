from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI(title="Course Score Analyzer")
app.mount("/static", StaticFiles(directory="static"), name="static")


class ComponentIn(BaseModel):
    name: str
    weight: float
    marks_obtained: float
    max_marks: float


class CourseIn(BaseModel):
    name: str
    credits: int
    target_score: float | None = None
    components: list[ComponentIn]


class AnalyzeRequest(BaseModel):
    courses: list[CourseIn]


def compute_target_info(
    target_score: float | None,
    current_weighted: float,
    total_weight: float,
) -> dict | None:
    if target_score is None:
        return None

    remaining_weight = round(100.0 - total_weight, 2)
    needed_points = target_score - current_weighted

    if remaining_weight > 0:
        required_pct = round((needed_points / remaining_weight) * 100.0, 2)
        if required_pct <= 0:
            status = f"Target of {target_score}% already locked in."
        elif required_pct <= 100:
            status = (
                f"Need {required_pct}% across the remaining {remaining_weight}% weight "
                f"to hit {target_score}%."
            )
        else:
            status = (
                f"Needs {required_pct}% on remaining {remaining_weight}% weight "
                f"(above 100% needed for {target_score}%)."
            )
    else:
        required_pct = None
        if current_weighted >= target_score:
            status = f"100% weight accounted for — target of {target_score}% achieved."
        else:
            status = (
                f"100% weight accounted for — finished at {current_weighted}% "
                f"(target {target_score}% missed by {round(target_score - current_weighted, 2)} pts)."
            )

    return {
        "target_score": target_score,
        "completed_weight": round(total_weight, 2),
        "remaining_weight": remaining_weight,
        "required_remaining_pct": required_pct,
        "target_status": status,
    }


@app.get("/")
def read_index():
    return FileResponse("static/index.html")


@app.post("/analyze")
def analyze_courses(payload: AnalyzeRequest):
    results = []
    total_weighted_points = 0.0
    total_credits = 0

    for course in payload.courses:
        weighted_marks = []
        raw_percentages = []
        total_weight = 0.0
        warnings = []

        for comp in course.components:
            total_weight += comp.weight
            if comp.max_marks <= 0:
                warnings.append(
                    f"'{comp.name}' has max marks <= 0; treated as 0%."
                )
                mar_frac = 0.0
            else:
                mar_frac = comp.marks_obtained / comp.max_marks

            weighted_marks.append(mar_frac * comp.weight)
            raw_percentages.append(mar_frac * 100)

        if round(total_weight, 2) > 100.0:
            warnings.append(
                f"Component weights sum to {round(total_weight, 2)}% (exceeds 100%)."
            )

        final_weighted = round(sum(weighted_marks), 2)
        unweighted_avg = (
            round(sum(raw_percentages) / len(raw_percentages), 2)
            if raw_percentages
            else 0.0
        )

        total_weighted_points += final_weighted * course.credits
        total_credits += course.credits

        results.append(
            {
                "name": course.name or "Untitled Course",
                "credits": course.credits,
                "final_weighted_score": final_weighted,
                "unweighted_component_average": unweighted_avg,
                "target_info": compute_target_info(
                    course.target_score, final_weighted, total_weight
                ),
                "warnings": warnings,
            }
        )

    semester_avg = (
        round(total_weighted_points / total_credits, 2) if total_credits > 0 else 0.0
    )

    return {
        "courses": results,
        "total_credits": total_credits,
        "semester_average": semester_avg,
    }