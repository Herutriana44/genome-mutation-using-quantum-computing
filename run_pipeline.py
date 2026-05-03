"""
Jalankan pipeline penuh dari root proyek:
baca CSV (kolom `genome`) → simulasi Qiskit → tambah kolom `genome_mutated`.

Contoh:
  python run_pipeline.py
  python run_pipeline.py data/genomes_dummy.csv --out output/results.csv
  python run_pipeline.py data/genomes_dummy.csv --shots 4096 --seed 123
"""

from __future__ import annotations

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.pipeline import main

if __name__ == "__main__":
    main()
