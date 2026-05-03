"""
Pipeline: baca genome dari CSV, jalankan sirkuit ter-skala di simulator,
hasilkan string nukleotida hasil mutasi (panjang sama dengan input).
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from qiskit import QuantumCircuit, transpile

from .encoding import bits_to_nucleotide, nucleotide_to_bits
from .quantum_circuit import apply_nucleotide_block


def build_genome_mutation_circuit(genome: str) -> QuantumCircuit:
    """
    Satu sirkuit: untuk tiap posisi i, qubit 4i..4i+3 = q0,q1,q2,q3.
    Input klasik di-encode ke |b0,b1,0,0> dengan X pada q0/q1 jika bit 1.
    Ukur q0 dan q1 per blok ke register klasik (2 bit per nukleotida).
    """
    genome = genome.upper()
    n = len(genome)
    qc = QuantumCircuit(4 * n, 2 * n)

    for i, ch in enumerate(genome):
        base = 4 * i
        q0, q1, q2, q3 = base, base + 1, base + 2, base + 3
        b0, b1 = nucleotide_to_bits(ch)

        if b0:
            qc.x(q0)
        if b1:
            qc.x(q1)

        apply_nucleotide_block(qc, q0, q1, q2, q3)

        c0, c1 = 2 * i, 2 * i + 1
        qc.measure(q0, c0)
        qc.measure(q1, c1)

    return qc


def _counts_to_most_likely_bitstring(counts: dict[str, int], num_classical_bits: int) -> str:
    if not counts:
        raise RuntimeError("Tidak ada hasil pengukuran")
    best = max(counts, key=counts.get)
    if len(best) != num_classical_bits:
        raise ValueError(f"Panjang bitstring counts {len(best)!r} != {num_classical_bits}")
    return best


def decode_measurement_bitstring(bitstr: str, genome_length: int) -> str:
    """
    bitstr: hasil satu shot / modus — Qiskit menyusun c_{n-1} ... c_0
    dengan c0 LSB (kanan dalam string biner standar counts).
    Untuk register [c0,c1,...,c_{2N-1}], key counts '...' : indeks kanan = c0.
    """
    if len(bitstr) != 2 * genome_length:
        raise ValueError(f"Panjang bitstring {len(bitstr)} != {2 * genome_length}")

    # bitstr[k] corresponds to c_{2N-1-k} in typical Qiskit output
    out = []
    for i in range(genome_length):
        c0 = int(bitstr[-(2 * i + 1)])
        c1 = int(bitstr[-(2 * i + 2)])
        out.append(bits_to_nucleotide(c0, c1))
    return "".join(out)


def run_mutation(
    genome: str,
    *,
    shots: int = 2048,
    seed_simulator: int | None = 42,
) -> tuple[str, dict[str, int]]:
    from qiskit_aer import AerSimulator

    genome = genome.upper()
    qc = build_genome_mutation_circuit(genome)
    backend = AerSimulator()
    # Jangan memanggil transpile(..., backend): AerSimulator di beberapa setup
    # (mis. Colab) membawa coupling_map terbatas (~29 qubit), sehingga sirkuit
    # 4×N (N>7) memicu CircuitTooWideForTarget. Transpile tanpa target = layout bebas.
    tqc = transpile(qc, optimization_level=0)
    run_kw: dict = {"shots": shots}
    if seed_simulator is not None:
        run_kw["seed_simulator"] = seed_simulator
    job = backend.run(tqc, **run_kw)
    counts = job.result().get_counts()
    bitstr = _counts_to_most_likely_bitstring(counts, 2 * len(genome))
    mutated = decode_measurement_bitstring(bitstr, len(genome))
    return mutated, counts


def run_csv_pipeline(
    csv_path: Path,
    *,
    genome_column: str = "genome",
    shots: int = 2048,
    seed: int | None = 42,
) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    if genome_column not in df.columns:
        raise KeyError(f"Kolom {genome_column!r} tidak ada di CSV")

    mutated_col = []
    for g in df[genome_column].astype(str):
        m, _ = run_mutation(g.strip().upper(), shots=shots, seed_simulator=seed)
        mutated_col.append(m)

    out = df.copy()
    out["genome_mutated"] = mutated_col
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Pipeline mutasi genome kuantum (Qiskit)")
    parser.add_argument(
        "csv",
        type=Path,
        nargs="?",
        default=Path(__file__).resolve().parent.parent / "data" / "genomes_dummy.csv",
        help="Path ke CSV dengan kolom genome",
    )
    parser.add_argument("--shots", type=int, default=2048)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=None, help="Simpan hasil CSV ke path ini")
    args = parser.parse_args()

    result = run_csv_pipeline(args.csv, shots=args.shots, seed=args.seed)
    pd.set_option("display.max_colwidth", None)
    print(result.to_string(index=False))
    if args.out:
        result.to_csv(args.out, index=False)
        print(f"\nDisimpan: {args.out}")
