"""Compare a fresh run against the committed, case-specific conclusions."""
import argparse
import json
from pathlib import Path


def stable(key,d):
    if key==16:
        for records in d["vendor"].values():
            for record in records.values():
                record.pop("elapsed_s")
    if key==17:
        for record in d["paths"].values():
            record.pop("create_open_s")
    if key==18:
        for record in d["results"].values():
            for stage in ("before","after"):
                for rule,locations in record[stage].items():
                    if isinstance(locations,list):
                        record[stage][rule]=len(locations)
            for edit in record["edits"]:
                edit["event"].pop("id")
    return d


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("run",type=Path)
    a=p.parse_args()
    base=Path(__file__).with_name("results")
    for package in range(13,19):
        actual=json.loads((a.run/str(package)/"result.json").read_text())
        expected=json.loads((base/f"{package}.json").read_text())
        assert stable(package,actual)==stable(package,expected),f"Reproduction mismatch {package}"
        print(f"{package}: semantic measurements match")
