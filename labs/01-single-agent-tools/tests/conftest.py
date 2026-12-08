import sys
from pathlib import Path

# Make the lab folder importable so tests can `import study_buddy`.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
