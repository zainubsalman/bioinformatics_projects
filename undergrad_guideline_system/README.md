Undergraduate Guideline System

A code that helps intermediate (FSc) students in Pakistan see which universities
they can realistically apply to. Enter your Matric and FSc Part I marks and your top
three departments, and it compares your aggregate with each university's 2023
closing merit.

**Live demo:** https://undergrad-guideline.streamlit.app/

## Features

- Calculates your aggregate using each university's own formula
- Checks your top three department choices across three universities
- Labels each program **Eligible**, **Could apply** (within 3 points of the closing
  merit) or **Not eligible**
- Shows a program-by-program table with your aggregate, the closing merit and the gap
- Covers 87 departments and 214 programs (morning and evening/self-support shifts)
- Also has a command-line version

## Universities and aggregate formulas

No entry test is included.

| University | Formula |
|---|---|
| University of the Punjab (PU), Lahore | 40% Matric + 60% FSc Part I |
| GC University (GCU), Lahore | 20% Matric + 80% FSc Part I |
| Quaid-i-Azam University (QAU), Islamabad | 30% Matric + 70% FSc Part I |

## Run it locally

Requires Python 3.9 to 3.12 (3.12 recommended).

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

To use the command-line version instead:

```bash
python backend.py
```

## Project structure

```
undergrad_guideline_system/
├── app.py                     # Streamlit user interface
├── backend.py                 # Aggregate calculation, merit comparison, CLI
├── requirements.txt
└── data/
    └── merit_lists_2023.csv   # 2023 closing merits for PU, GCU and QAU
```

## Data sources

- **PU:** official "Undergraduate Programs Merit of Last Year 2023" PDF
- **GCU:** EduVision "GCU closing merit 2023" table (third-party)
- **QAU:** EduVision "QAU BS merit list 2023", open-merit column (third-party)

Where the layout of a source was unclear, the `note` column in the CSV says so.

## Disclaimer

This tool is for guidance only. Closing merits change every year, and the GCU and
QAU figures come from a third-party website. Always check the official university
admission notices before applying.

## Built with

Python · pandas · Streamlit
