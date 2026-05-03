"""Pemetaan nukleotida (uppercase) ke 2 bit dan sebaliknya."""

_NT_TO_BITS = {
    "A": (0, 0),
    "C": (0, 1),
    "G": (1, 0),
    "T": (1, 1),
}
_BITS_TO_NT = {v: k for k, v in _NT_TO_BITS.items()}


def nucleotide_to_bits(nt: str) -> tuple[int, int]:
    nt = nt.upper()
    if nt not in _NT_TO_BITS:
        raise ValueError(f"Nukleotida tidak valid: {nt!r} (harus A,C,G,T)")
    return _NT_TO_BITS[nt]


def bits_to_nucleotide(b0: int, b1: int) -> str:
    return _BITS_TO_NT[(int(b0), int(b1))]


def genome_to_bit_pairs(genome: str) -> list[tuple[int, int]]:
    return [nucleotide_to_bits(c) for c in genome.upper()]


def bit_pairs_to_genome(pairs: list[tuple[int, int]]) -> str:
    return "".join(bits_to_nucleotide(b0, b1) for b0, b1 in pairs)
