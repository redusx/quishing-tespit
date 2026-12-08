import sys
from pathlib import Path

# Testlerin backend klasöründen bağımsız olarak "app" paketini bulabilmesi için
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
