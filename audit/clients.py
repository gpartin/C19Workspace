"""Exercise each historical import in isolation using the current LEAN_PATH."""
from pathlib import Path
import subprocess
import tempfile

imports = ("LeanEinstein.Corkscrew", "LeanEinstein.ApprovedLight",
           "LeanEinstein.Stage2.CorkscrewMaxwell", "LeanLorentz.VacuumSectorChecks",
           "LeanLorentz")
checks = Path(__file__).with_name("legacy.txt").read_text(encoding="utf8").splitlines()
if len(set(checks)) != 37:
    raise ValueError("Expected 37 distinct legacy names")
with tempfile.TemporaryDirectory() as folder:
    for module in imports:
        file = Path(folder) / "Client.lean"
        file.write_bytes(("import " + module + "\n" +
                          "".join("#check " + n + "\n" for n in checks)).encode())
        subprocess.run(["lean", file], check=True)
