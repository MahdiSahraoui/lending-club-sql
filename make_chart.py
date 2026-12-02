"""
make_chart.py
Draws default rate by grade, one line per loan term, from
results/02_default_by_grade_and_term.csv. An SVG is a picture written as text,
so no chart library is needed.

    python make_chart.py
"""

import pandas as pd

data = pd.read_csv("results/02_default_by_grade_and_term.csv")
grades = sorted(data["grade"].unique())

BLUE = "#257de0"
ORANGE = "#f47230"

# Each line: label, term, column, color, dash style, label shift (so labels do not overlap)
LINES = [
    ("36 months", 36, "default_pct", BLUE, "none", 12),
    ("60 months, all loans", 60, "default_pct", ORANGE, "none", 0),
    ("60 months, finished only", 60, "default_pct_fin", ORANGE, "6 5", 4),
]


def x(i):        # grade number 0 to 6 -> position from the left
    return 70 + i * 78


def y(pct):      # percent 0 to 60 -> position from the top (SVG counts down)
    return 370 - pct * 5


svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 740 425" font-family="Arial, sans-serif" font-size="13">',
    '<rect width="740" height="425" fill="#ffffff"/>',
    '<text x="20" y="26" font-size="17" font-weight="bold" fill="#191919">Default rate by grade and loan term, 2015 loans</text>',
    '<text x="20" y="46" fill="#666666">Percent charged off or in default by the end of 2018</text>',
]

# Grid lines, percent labels and grade labels.
for pct in range(0, 61, 10):
    svg.append(f'<line x1="50" x2="550" y1="{y(pct)}" y2="{y(pct)}" stroke="#e7e7e7"/>')
    svg.append(f'<text x="44" y="{y(pct) + 4}" text-anchor="end" fill="#666666">{pct}%</text>')
for i, grade in enumerate(grades):
    svg.append(f'<text x="{x(i)}" y="391" text-anchor="middle" fill="#191919">{grade}</text>')
svg.append('<text x="304" y="413" text-anchor="middle" fill="#666666">Loan grade (A = lowest risk)</text>')

# The lines, the dots and the label at the end of each line.
for label, term, column, color, dash, shift in LINES:
    values = data[data["term_months"] == term].set_index("grade")[column]
    points = " ".join(f"{x(i)},{y(values[g]):.1f}" for i, g in enumerate(grades))
    svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="{dash}"/>')
    for i, g in enumerate(grades):
        svg.append(f'<circle cx="{x(i)}" cy="{y(values[g]):.1f}" r="4" fill="{color}" stroke="#ffffff" stroke-width="1.5">'
                   f'<title>{label}, grade {g}: {values[g]}%</title></circle>')
    svg.append(f'<text x="{x(6) + 12}" y="{y(values["G"]) + shift:.1f}" fill="#191919">{label}</text>')

svg.append("</svg>")

with open("results/default_by_grade_and_term.svg", "w", encoding="utf-8") as f:
    f.write("\n".join(svg))
print("Saved results/default_by_grade_and_term.svg")
