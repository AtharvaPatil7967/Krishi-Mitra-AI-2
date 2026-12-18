"""Manage a reviewed local corpus; acquisition alone never publishes changes."""
import sys
from pathlib import Path
import argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"backend"))
from app.knowledge.repository import publish

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("operation",choices=["import","rebuild","enable","disable","delete"])
    parser.add_argument("article",nargs="?")
    args = parser.parse_args()
    print(publish(args.operation,args.article))
