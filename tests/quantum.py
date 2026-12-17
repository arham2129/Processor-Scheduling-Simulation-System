"""Run with python tests/quantum.py PATH_TO_SCHEDULER after building the CLI."""
from pathlib import Path
import subprocess
import sys
import unittest
import tempfile


SCHEDULER = Path(sys.argv.pop(1)).resolve()


def run_menu(*choices, cwd=None):
    result = subprocess.run(
        [SCHEDULER], input="".join(f"{n}\n" for n in (*choices, 0)),
        cwd=cwd, capture_output=True, text=True, timeout=10, check=True,
    )
    return result.stdout


class QuantumTests(unittest.TestCase):
    def test_user_queue_uses_new_quantum(self):
        output = run_menu(1, 1, 0, 5, 2, 1, 2, 0, 1, 2, 2, 7, 4, 3, 2, 4)
        self.assertIn("User queue time quantum updated to 2", output)
        self.assertIn("Multilevel Queue (quantum=2)", output)
        self.assertRegex(output, r"Process P2 completed\s+\(TAT=3,")

    def test_system_queue_stays_fcfs(self):
        output = run_menu(1, 1, 0, 5, 1, 1, 2, 0, 1, 2, 2, 7, 4, 3, 2, 4)
        self.assertIn("Multilevel Queue (quantum=2)", output)
        self.assertRegex(output, r"Process P2 completed\s+\(TAT=6,")

    def test_changed_inputs_invalidate_results(self):
        for change in [(3, 2), (1, 2, 0, 1, 2)]:
            with self.subTest(change=change), tempfile.TemporaryDirectory() as tmp:
                output = run_menu(1, 1, 0, 5, 2, 2, 7, 4, 4, *change, 7, 0, cwd=tmp)
                self.assertIn("No simulation results to save", output)

    def test_updated_quantum_survives_reload(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_menu(1, 1, 0, 5, 2, 2, 7, 4, 3, 2, 5, "saved.txt", cwd=tmp)
            output = run_menu(6, "saved.txt", 4, cwd=tmp)
            self.assertIn("Multilevel Queue (quantum=2)", output)

    def test_invalid_quantum_preserves_current_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            for value in ["0", "100000", "2x"]:
                Path(tmp, "bad.txt").write_text(
                    f"Scheduling Algorithm: MLFQ\nTime Quantum: {value}\n"
                )
                output = run_menu(1, 1, 0, 5, 2, 2, 7, 4, 6, "bad.txt", 4, cwd=tmp)
                self.assertIn("Multilevel Queue (quantum=4)", output)

    def test_other_schedulers(self):
        self.assertIn("does not use a time quantum", run_menu(2, 1, 3))
        self.assertIn("Round Robin time quantum updated to 2", run_menu(2, 2, 4, 3, 2))
        self.assertIn("Q0=2  Q1=4  Q2=8", run_menu(2, 3, 4, 3, 2))


if __name__ == "__main__":
    unittest.main()
