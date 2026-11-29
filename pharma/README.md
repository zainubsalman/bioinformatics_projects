# Pharmacoinformatics: PARP1 Domain Interactions (Wild Type vs Zinc-Associated)

A group project for the Pharmacoinformatics course (BS Bioinformatics, 7th semester, January 2024).

The project compares how the domains of **PARP1** (poly(ADP-ribose) polymerase 1) interact with each other in two molecular dynamics (MD) simulations:

| Simulation | File | Label in results |
|---|---|---|
| PARP1 + DNA | `PARP-DNA_All.UU.avg.dat` | wild type |
| PARP1 + DNA + zinc + NAD+ | `parp-dna-zn-nad_All.UU.avg.dat` | with zinc |

PARP1 is a DNA-repair enzyme and a major target for cancer drugs (PARP inhibitors). The idea is to see whether binding zinc changes which hydrogen bonds hold PARP1's domains together, and how stable those bonds are.

## How it works

The input is hydrogen-bond data from each MD trajectory (5000 frames). Each row is one hydrogen bond:

| Column | Meaning |
|---|---|
| `Acceptor`, `DonorH`, `Donor` | atoms involved, e.g. `GLU_943@OE1` |
| `Frames` | number of frames in which the bond was present |
| `Frac` | fraction of frames in which the bond was present (0–1) |
| `AvgDist`, `AvgAng` | average bond distance (Å) and angle (°) |

The pipeline in [`domain_interactions.py`](pharma%20project/domain_interactions.py) runs these steps on each simulation:

0. **File preparation.** Convert the `.avg.dat` files to Excel and clean the residue names (`GLU 943` → `GLU_943`).
1. **Domain filtering.** Keep only the hydrogen bonds between residues that belong to the domain pairs being studied. The domain pairs are listed in `RESIDUES FILE.xlsx`, and each domain's start and end positions are in `domain ranges.xlsx`. Output: `*_filtered.xlsx`.
2. **Significance threshold.** Keep only interactions present in at least 20% of frames (`Frac >= 0.2`). Output: `*_filtered_0.2.xlsx`.
3. **Pairwise summary.** Merge the atom-level bonds into residue–residue pairs and recalculate `Frac`. Output: `*_pairwise.xlsx`.
4. **Singular summary.** Summarise per residue: how much each residue takes part in hydrogen bonding within each domain interaction. Output: `*_singular.xlsx`.
5. **Comparison.** Put the wild-type and with-zinc results side by side for each domain interaction:
   - `pairwise_comparison.xlsx` (residue pairs)
   - `singular_comparison.xlsx` (single residues)

## Files

```
pharma/
├── Pharmacoinformatics_report.docx   background: PARP1, the data and the method
├── group_report.docx                 final report, explaining each step of the pipeline
├── pharma project/
│   ├── domain_interactions.py        full pipeline (steps 0–5)
│   ├── filter.py                     step 2 on its own
│   ├── pairwise_singular.py          steps 3–4 on their own
│   ├── pairwise_comparison.py        step 5, pairwise
│   ├── singular_comparison.py        step 5, singular
│   ├── PARP-DNA_All.UU.avg.dat       raw MD data, wild type
│   ├── parp-dna-zn-nad_All.UU.avg.dat  raw MD data, with zinc
│   ├── RESIDUES FILE.xlsx            interface residues for each domain pair
│   ├── domain ranges.xlsx            start/end residue of each domain
│   ├── *_All.xlsx … *_singular.xlsx  intermediate and final results for each simulation
│   ├── pairwise_comparison.xlsx      final comparison, residue pairs
│   ├── singular_comparison.xlsx      final comparison, single residues
│   └── notes.docx                    working notes
└── Learning Resources/               course lectures and papers (docking: DOCK, FlexX, GOLD, Glide XP; protein–protein interactions; ML)
```

## Running it

Tested with Python 3.10, pandas 2.0.2, numpy 1.24.3, openpyxl 3.1.2.

```bash
pip install pandas numpy openpyxl
cd "pharma project"
python domain_interactions.py
```

The script asks for each input file in turn: the residue file, the domain-range file, the cleaned MD file, and the threshold (`0.2`). Run it once for each simulation. Then run the two comparison scripts:

```bash
python pairwise_comparison.py
python singular_comparison.py
```

All the intermediate and final Excel files are already included, so you can look at the results without running anything.
