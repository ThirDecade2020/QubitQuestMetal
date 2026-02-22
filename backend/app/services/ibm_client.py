from dataclasses import dataclass
from typing import Optional

from qiskit_ibm_runtime import QiskitRuntimeService


@dataclass(frozen=True)
class IBMBackendInfo:
    company: str
    qubit_type: str
    backend_name: str


# MVP: IBM Quantum superconducting transmon hardware
IBM_INFO = IBMBackendInfo(
    company="IBM Quantum",
    qubit_type="Superconducting (Transmon)",
    backend_name="ibm_fez",
)


def get_service(ibm_token: str) -> QiskitRuntimeService:
    """
    Create an IBM Qiskit Runtime service using a user-provided token.
    We do not store tokens in the database.
    """
    return QiskitRuntimeService(channel="ibm_quantum_platform", token=ibm_token)


def get_backend(service: QiskitRuntimeService, backend_name: Optional[str] = None):
    """
    Return the backend object by name.
    """
    name = backend_name or IBM_INFO.backend_name
    return service.backend(name)
