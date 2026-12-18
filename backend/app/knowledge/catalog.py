"""Only these publisher article IDs can be acquired. Geography describes trial scope."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data" / "knowledge"
BASE = "https://journal.iahs.org.in/index.php/ijh/article/view/"
LICENSE = "https://creativecommons.org/licenses/by-sa/4.0/"
ARTICLES = {
    "1432": ("tomato", "irrigation", "India; location unspecified in abstract"),
    "2180": ("tomato", "irrigation", "Chhattisgarh"),
    "2376": ("potato", "irrigation", "Rajasthan"),
    "1640": ("potato", "soil nutrition", "Meghalaya"),
    "1451": ("onion", "irrigation", "India; location unspecified in abstract"),
    "1543": ("onion", "soil nutrition", "India; location unspecified in abstract"),
    "1919": ("brinjal", "soil nutrition", "India; location unspecified in abstract"),
    "2618": ("cabbage", "soil nutrition", "India; location unspecified in abstract"),
    "1972": ("tomato", "disease resistance", "Hyderabad"),
    "1671": ("tomato", "protected cultivation", "Punjab"),
}
