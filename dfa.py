"""
dfa.py
Implementasi Deterministic Finite Automata (DFA) untuk validasi
digit kontrol (check digit) nomor ISBN-13.

State DFA direpresentasikan sebagai pasangan (posisi, sisa_bagi_mod_10).
Karena posisi dan sisa bagi sama-sama berjumlah terhingga, mesin ini
tetap murni sebuah DFA (bukan otomata dengan memori tak terbatas).

Alfabet input : {'0', '1', ..., '9'}
Aturan transisi: setiap digit dikalikan bobot berselang-seling (1, 3, 1, 3, ...)
                 lalu dijumlahkan ke sisa bagi berjalan (mod 10).
State accept  : setelah 13 digit terbaca, sisa bagi berjalan harus 0.
"""

from dataclasses import dataclass, field


@dataclass
class DFAStep:
    position: int
    digit: int
    weight: int
    running_sum_mod10: int


@dataclass
class DFAResult:
    input_raw: str
    input_clean: str
    steps: list = field(default_factory=list)
    accepted: bool = False
    complete: bool = False
    final_sum: int = 0
    reject_reason: str = ""


def run_dfa(raw_isbn: str) -> DFAResult:
    """Menjalankan simulasi DFA atas string ISBN yang diberikan."""
    cleaned = "".join(ch for ch in raw_isbn if ch.isdigit())
    result = DFAResult(input_raw=raw_isbn, input_clean=cleaned)

    if len(cleaned) != 13:
        result.complete = False
        result.accepted = False
        result.reject_reason = (
            f"Panjang input {len(cleaned)} digit, DFA membutuhkan tepat 13 digit."
        )
        return result

    state_sum = 0  # state awal q0
    for i, ch in enumerate(cleaned):
        digit = int(ch)
        weight = 1 if i % 2 == 0 else 3
        state_sum = (state_sum + digit * weight) % 10
        result.steps.append(DFAStep(
            position=i + 1,
            digit=digit,
            weight=weight,
            running_sum_mod10=state_sum,
        ))

    result.complete = True
    result.final_sum = state_sum
    result.accepted = state_sum == 0
    if not result.accepted:
        result.reject_reason = f"Sisa bagi akhir = {state_sum}, seharusnya 0 (state reject)."

    return result


def result_to_dict(result: DFAResult) -> dict:
    """Ubah DFAResult menjadi dict agar mudah di-serialize sebagai JSON."""
    return {
        "input_raw": result.input_raw,
        "input_clean": result.input_clean,
        "complete": result.complete,
        "accepted": result.accepted,
        "final_sum": result.final_sum,
        "reject_reason": result.reject_reason,
        "steps": [
            {
                "position": s.position,
                "digit": s.digit,
                "weight": s.weight,
                "running_sum_mod10": s.running_sum_mod10,
            }
            for s in result.steps
        ],
    }


if __name__ == "__main__":
    # Uji cepat lewat terminal: python dfa.py 9788417347000
    import sys
    test_isbn = sys.argv[1] if len(sys.argv) > 1 else "9788417347000"
    r = run_dfa(test_isbn)
    print(f"Input     : {test_isbn}")
    print(f"Diterima  : {r.accepted}")
    print(f"Sum akhir : {r.final_sum}")
    if not r.accepted:
        print(f"Alasan    : {r.reject_reason}")
