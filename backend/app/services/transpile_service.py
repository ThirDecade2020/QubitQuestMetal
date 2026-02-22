from qiskit import QuantumCircuit, transpile

def transpile_for_backend(qc: QuantumCircuit, backend) -> QuantumCircuit:
    """
    Transpile a circuit so it matches the target backend's supported instructions.
    We keep optimization modest for MVP and fix a seed for reproducibility.
    """
    return transpile(
        qc,
        backend=backend,
        optimization_level=1,
        seed_transpiler=42,
    )
