import getpass
from qiskit_ibm_runtime import QiskitRuntimeService

def main():
    token = getpass.getpass("Paste IBM Quantum token (input hidden): ").strip()

    service = QiskitRuntimeService(
        channel="ibm_quantum_platform",
        token=token,
    )

    backends = service.backends(simulator=False, operational=True)

    print("\nOperational real backends:\n")
    for b in backends:
        pending = getattr(b.status(), "pending_jobs", None)
        num_qubits = getattr(b, "num_qubits", None)
        print(f"- {b.name:25s} qubits={num_qubits} pending_jobs={pending}")

if __name__ == "__main__":
    main()
