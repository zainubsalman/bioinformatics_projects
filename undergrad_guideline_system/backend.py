"""
Undergraduate Guideline System (backend)
======================================================================

Given a student's Matric and FSc marks and their top three department
choices, tell them which universities they are eligible for (or could
still apply to), based on each university's 2023 closing merit.

Universities: University of the Punjab (PU), GC University Lahore (GCU),
Quaid-i-Azam University (QAU).

Aggregate formulas (no entry test):
    PU  : 40% Matric + 60% FSc Part I
    GCU : 20% Matric + 80% FSc Part I
    QAU : 30% Matric + 70% FSc Part I

Data: data/merit_lists_2023.csv. Sources:
    PU  : official "Undergraduate Programs Merit of Last Year 2023" PDF
    GCU : EduVision "GCU closing merit 2023" table (third-party)
    QAU : EduVision "QAU BS merit list 2023" open-merit column (third-party)
Rows whose layout was ambiguous in the source say so in the `note` column.

The FSc group (Pre-Medical / Pre-Engineering) is recorded for information
only. It is not used in any calculation.

Run `python backend.py` for a command-line version, or
`streamlit run app.py` for the user interface.
"""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

DATA_FILE = Path(__file__).parent / "data" / "merit_lists_2023.csv"

UNIVERSITIES = {
    "PU": "University of the Punjab, Lahore",
    "GCU": "GC University, Lahore",
    "QAU": "Quaid-i-Azam University, Islamabad",
}

# Weight of each mark component (percentages, 0-100) per university.
FORMULAS = {
    "PU": {"matric": 40, "fsc_part1": 60},
    "GCU": {"matric": 20, "fsc_part1": 80},
    "QAU": {"matric": 30, "fsc_part1": 70},
}

FSC_GROUPS = ("Pre-Medical", "Pre-Engineering")

# An aggregate up to this many points below the closing merit is
# reported as "Could apply". Merit lists move from year to year.
COULD_APPLY_MARGIN = 3.0

ELIGIBLE = "Eligible"
COULD_APPLY = "Could apply"
NOT_ELIGIBLE = "Not eligible"


@dataclass
class Student:
    name: str
    age: int
    fsc_group: str
    matric: float     # Matric percentage
    fsc_part1: float  # FSc Part I percentage

    def validate(self):
        if not self.name.strip():
            raise ValueError("Name is required.")
        if not 10 <= self.age <= 60:
            raise ValueError("Age must be between 10 and 60.")
        if self.fsc_group not in FSC_GROUPS:
            raise ValueError(f"FSc group must be one of {FSC_GROUPS}.")
        for label, value in [("Matric", self.matric),
                             ("FSc Part I", self.fsc_part1)]:
            if not 0 <= value <= 100:
                raise ValueError(f"{label} percentage must be between 0 and 100.")


def load_merit_lists(path=DATA_FILE):
    df = pd.read_csv(path)
    df["note"] = df["note"].fillna("")
    return df


def list_departments(merit_df):
    return sorted(merit_df["department"].unique())


def calculate_aggregate(student, university):
    weights = FORMULAS[university]
    total = sum(weights.values())
    score = sum(getattr(student, part) * w for part, w in weights.items())
    return round(score / total, 2)


def calculate_aggregates(student):
    return {uni: calculate_aggregate(student, uni) for uni in FORMULAS}


def merit_status(aggregate, closing_merit):
    if aggregate >= closing_merit:
        return ELIGIBLE
    if aggregate >= closing_merit - COULD_APPLY_MARGIN:
        return COULD_APPLY
    return NOT_ELIGIBLE


def evaluate(student, choices, merit_df):
    """Compare the student against every listed program for their choices.

    Returns one row per (choice, university, shift) with the student's
    aggregate, the closing merit, the gap and the status.
    """
    student.validate()
    choices = [c for c in choices if c]
    if not choices:
        raise ValueError("Pick at least one department.")
    if len(set(choices)) != len(choices):
        raise ValueError("Each department choice must be different.")
    unknown = set(choices) - set(merit_df["department"])
    if unknown:
        raise ValueError(f"Unknown department(s): {', '.join(sorted(unknown))}")

    aggregates = calculate_aggregates(student)
    rows = []
    for rank, dept in enumerate(choices, start=1):
        for rec in merit_df[merit_df["department"] == dept].itertuples():
            agg = aggregates[rec.university]
            rows.append({
                "choice": rank,
                "department": dept,
                "university": rec.university,
                "shift": rec.shift,
                "program": rec.program_as_listed,
                "your_aggregate": agg,
                "closing_merit": rec.closing_merit,
                "gap": round(agg - rec.closing_merit, 2),
                "status": merit_status(agg, rec.closing_merit),
                "source": rec.source,
                "note": rec.note,
            })
    result = pd.DataFrame(rows)
    order = {ELIGIBLE: 0, COULD_APPLY: 1, NOT_ELIGIBLE: 2}
    return result.sort_values(
        ["choice", "status", "gap"],
        key=lambda s: s.map(order) if s.name == "status" else s,
        ascending=[True, True, False],
    ).reset_index(drop=True)


def recommend(results):
    """Summarise per university: which choices are eligible / could apply."""
    summary = {}
    for uni in UNIVERSITIES:
        sub = results[results["university"] == uni]
        summary[uni] = {
            ELIGIBLE: sorted(set(sub.loc[sub["status"] == ELIGIBLE, "department"])),
            COULD_APPLY: sorted(
                set(sub.loc[sub["status"] == COULD_APPLY, "department"])
                - set(sub.loc[sub["status"] == ELIGIBLE, "department"])
            ),
        }
    return summary


# ---------------------------------------------------------------- CLI ----

def _ask(prompt, cast=str, check=lambda v: True):
    while True:
        try:
            value = cast(input(prompt).strip())
            if check(value):
                return value
        except ValueError:
            pass
        print("  Invalid input, try again.")


def main():
    merit_df = load_merit_lists()
    departments = list_departments(merit_df)

    print("=" * 60)
    print(" Undergraduate Guideline System (2023 merit lists)")
    print("=" * 60)
    name = _ask("Name: ", str, lambda v: bool(v))
    age = _ask("Age: ", int, lambda v: 10 <= v <= 60)
    group = _ask("FSc group (1 = Pre-Medical, 2 = Pre-Engineering): ",
                 int, lambda v: v in (1, 2))
    pct = lambda v: 0 <= v <= 100
    matric = _ask("Matric percentage: ", float, pct)
    part1 = _ask("FSc Part I percentage: ", float, pct)

    print("\nDepartments:")
    for i, d in enumerate(departments, start=1):
        print(f"  {i:3}. {d}")
    choices = []
    for n in range(1, 4):
        idx = _ask(f"Choice {n} (number): ", int,
                   lambda v: 1 <= v <= len(departments)
                   and departments[v - 1] not in choices)
        choices.append(departments[idx - 1])

    student = Student(name, age, FSC_GROUPS[group - 1], matric, part1)
    results = evaluate(student, choices, merit_df)

    print(f"\n{student.name} ({student.fsc_group}), your aggregates:")
    for uni, agg in calculate_aggregates(student).items():
        print(f"  {uni}: {agg:.2f}%")

    print()
    with pd.option_context("display.max_rows", None, "display.width", 140):
        print(results[["choice", "department", "university", "shift",
                       "your_aggregate", "closing_merit", "gap", "status"]]
              .to_string(index=False))

    print("\nSummary:")
    for uni, s in recommend(results).items():
        print(f"  {UNIVERSITIES[uni]}")
        print(f"    Eligible:    {', '.join(s[ELIGIBLE]) or '-'}")
        print(f"    Could apply: {', '.join(s[COULD_APPLY]) or '-'}")


if __name__ == "__main__":
    main()
