from qiskit import QuantumCircuit

def build_bell_pair() -> QuantumCircuit:
    """
    Build a 2-qubit Bell state circuit:
      - H on qubit 0
      - CX(0 -> 1)
      - Measure both qubits
    """
    qc = QuantumCircuit(2, 2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure([0, 1], [0, 1])
    return qc
