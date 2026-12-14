"""
qiskit_companion/shor_qiskit_check.py  --  OWNER: Person 1 (STRETCH GOAL)
=========================================================================
Runs the REAL quantum circuit of Shor's period finding for N = 15, a = 7
on Qiskit's simulator and saves a histogram picture.

Expected result: four peaks at measured values 0, 64, 128, 192 (out of 256),
about 25% each. These are exactly the spikes shown on the app's Shor page
(k = 0, Q/4, 2Q/4, 3Q/4 with Q = 256) -> the app's maths matches a real circuit.

Run (in a SEPARATE virtual environment from the app, see the PDF):
    pip install qiskit qiskit-aer matplotlib
    python shor_qiskit_check.py

This folder is NOT deployed and NOT in requirements.txt on purpose:
Qiskit is large and would slow down / break the Hugging Face build.
Tested with qiskit 2.6 and qiskit-aer 0.18.
"""

from collections import Counter

from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import QFTGate
from qiskit_aer import AerSimulator

N_COUNT = 8   # counting qubits -> Q = 2^8 = 256 (same Q as the app)
A = 7         # base a, N = 15


def c_amod15(a, power):
    """Controlled multiplication by a^power mod 15 on 4 work qubits
    (standard construction from the Qiskit textbook)."""
    if a not in [2, 4, 7, 8, 11, 13]:
        raise ValueError("a must be 2,4,7,8,11 or 13")
    U = QuantumCircuit(4)
    for _ in range(power):
        if a in [2, 13]:
            U.swap(2, 3); U.swap(1, 2); U.swap(0, 1)
        if a in [7, 8]:
            U.swap(0, 1); U.swap(1, 2); U.swap(2, 3)
        if a in [4, 11]:
            U.swap(1, 3); U.swap(0, 2)
        if a in [7, 11, 13]:
            for q in range(4):
                U.x(q)
    gate = U.to_gate()
    gate.name = f"{a}^{power} mod 15"
    return gate.control()


qc = QuantumCircuit(N_COUNT + 4, N_COUNT)
qc.h(range(N_COUNT))                 # register 1: superposition of all x
qc.x(N_COUNT)                        # register 2 starts in |1>
for q in range(N_COUNT):             # register 2 <- a^x mod 15
    qc.append(c_amod15(A, 2 ** q), [q] + [i + N_COUNT for i in range(4)])
qc.append(QFTGate(N_COUNT).inverse(), range(N_COUNT))   # (inverse) QFT
qc.measure(range(N_COUNT), range(N_COUNT))

sim = AerSimulator()
result = sim.run(transpile(qc, sim), shots=2048).result()
counts = result.get_counts()

as_int = Counter()
for bitstring, c in counts.items():
    as_int[int(bitstring, 2)] += c

print("Measured value (k)  ->  count   (expect peaks at 0, 64, 128, 192)")
for k, c in sorted(as_int.items()):
    print(f"{k:5d}  ->  {c}")

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ks = sorted(as_int)
    plt.figure(figsize=(8, 3.5))
    plt.bar([str(k) for k in ks], [as_int[k] for k in ks], color="#9333ea")
    plt.title("Shor's period finding, N = 15, a = 7 (Qiskit Aer, 2048 shots)")
    plt.xlabel("measured k (out of 256)")
    plt.ylabel("count")
    plt.tight_layout()
    plt.savefig("shor_qiskit_histogram.png", dpi=150)
    print("Saved shor_qiskit_histogram.png")
except ImportError:
    print("(Install matplotlib to also save a histogram picture.)")
