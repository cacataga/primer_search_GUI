from __future__ import annotations

from dataclasses import dataclass


VALID_BASES = {"A", "C", "G", "T"}
COMPLEMENT_MAP = {
    "A": "T",
    "T": "A",
    "C": "G",
    "G": "C",
}


@dataclass
class PrimerCheckResult:
    primer: str
    status: str
    match_position: int | None
    matched_sequence: str | None


def normalize_sequence(sequence: str) -> str:
    return sequence.strip().upper()


def validate_sequence(sequence: str) -> tuple[bool, str | None]:
    if not sequence:
        return False, "Sequence is empty."
    invalid = sorted({base for base in sequence if base not in VALID_BASES})
    if invalid:
        return False, f"Contains invalid/ambiguous bases: {', '.join(invalid)}"
    return True, None


def complement_sequence(sequence: str) -> str:
    return "".join(COMPLEMENT_MAP[base] for base in sequence)


def check_primer_match(primer: str, target_sequence: str) -> PrimerCheckResult:
    primer_norm = normalize_sequence(primer)
    if len(primer_norm) < 15:
        return PrimerCheckResult(
            primer=primer,
            status="Primer shorter than 15 bases",
            match_position=None,
            matched_sequence=None,
        )

    is_valid, error = validate_sequence(primer_norm)
    if not is_valid:
        return PrimerCheckResult(
            primer=primer,
            status=error or "Invalid primer",
            match_position=None,
            matched_sequence=None,
        )

    target_norm = normalize_sequence(target_sequence)
    last_15 = primer_norm[-15:]
    complement = complement_sequence(last_15)
    match_index = target_norm.find(complement)
    if match_index >= 0:
        return PrimerCheckResult(
            primer=primer,
            status="Match",
            match_position=match_index,
            matched_sequence=complement,
        )
    return PrimerCheckResult(
        primer=primer,
        status="No match",
        match_position=None,
        matched_sequence=complement,
    )
