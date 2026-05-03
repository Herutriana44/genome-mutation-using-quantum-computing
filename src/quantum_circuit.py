"""
Satu blok sirkuit kuantum per nukleotida (4 qubit: q0,q1 data biner; q2,q3 ancilla).
Struktur mengikuti diagram: H, RX(pi/2), RY(pi/2) pada q0 & q1; CX ke q2,q3;
barrier; P(pi/2), RY(pi/2) pada q0 & q1; CCX(q0,q1,q2).
"""

from math import pi

from qiskit import QuantumCircuit


def apply_nucleotide_block(
    qc: QuantumCircuit,
    q0: int,
    q1: int,
    q2: int,
    q3: int,
) -> None:
    qc.h(q0)
    qc.rx(pi / 2, q0)
    qc.ry(pi / 2, q0)

    qc.h(q1)
    qc.rx(pi / 2, q1)
    qc.ry(pi / 2, q1)

    qc.cx(q0, q2)
    qc.cx(q1, q3)

    qc.barrier()

    qc.p(pi / 2, q0)
    qc.ry(pi / 2, q0)
    qc.p(pi / 2, q1)
    qc.ry(pi / 2, q1)

    qc.ccx(q0, q1, q2)


def build_scaled_mutation_circuit(num_nucleotides: int) -> QuantumCircuit:
    """Sirkuit dengan 4 * N qubit, N blok identik (belum ada inisialisasi input)."""
    n = num_nucleotides
    qc = QuantumCircuit(4 * n)
    for i in range(n):
        base = 4 * i
        apply_nucleotide_block(qc, base, base + 1, base + 2, base + 3)
    return qc
