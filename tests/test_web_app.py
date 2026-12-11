import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from web_app import run_tool

def test_caesar_crack():
    assert "THE" in run_tool("caesar", "WKH NHB LV WKH LQVHFW").upper()

def test_prime():
    assert "3301 is prime" in run_tool("prime", "3301")
