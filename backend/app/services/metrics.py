from dataclasses import dataclass
from qiskit import QuantumCircuit

@dataclass(frozen=True)
class GateCounts:
    total_gates: int
    two_qubit_gates: int

def count_gates(qc: QuantumCircuit) -> GateCounts:
    """
    Count total gates and 2-qubit gates in a circuit.
    Notes:
      - We ignore measurements in the 'gate' totals for benchmarking clarity.
    """
    total = 0
    twoq = 0

    for instr, qargs, _cargs in qc.data:
        name = instr.name

        # ignore measurements/barriers for gate counting
        if name in ("measure", "barrier"):
            continue

        total += 1
        if len(qargs) == 2:
            twoq += 1

    return GateCounts(total_gates=total, two_qubit_gates=twoq)
