#!/usr/bin/env python3

import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"

def load(filename):
    return json.loads((DATA / filename).read_text())

relationships = load("relationships.json")["relationships"]
sources = load("source-index.json")["records"]
annotations = load("annotations.json")["annotations"]

source_ids = {record["id"] for record in sources}
annotation_ids = {annotation["id"] for annotation in annotations}

annotation_map = {
    "broadcast-2000-10-13": ["correction-2000-10-13"],
    "broadcast-2001-11-10": ["correction-2001-11-10"],
    "broadcast-2003-06-06": ["publication-shift-2003-06-06"],
    "broadcast-2003-08-01": ["missing-album-2003-08-01"],
    "broadcast-2004-02-07": ["filename-date-2004-02-07"],
    "broadcast-2004-04-16": ["publication-addition-2004-04-16"],
}

entries = []
errors = []
seen_ids = set()

for relationship in relationships:
    rid = relationship["id"]

    if rid in seen_ids:
        errors.append(f"Duplicate relationship ID: {rid}")
    seen_ids.add(rid)

    for source_id in relationship["sources"]:
        if source_id not in source_ids:
            errors.append(f"{rid}: unknown source {source_id}")

    linked_annotations = annotation_map.get(rid, [])
    for annotation_id in linked_annotations:
        if annotation_id not in annotation_ids:
            errors.append(f"{rid}: unknown annotation {annotation_id}")

    date = relationship.get("date")
    proposed_date = relationship.get("proposed_date")

    if date is not None:
        date_basis = "relationship_date"
    elif proposed_date is not None:
        date_basis = "proposed"
    else:
        date_basis = "unknown"

    entry = {
        "id": rid,
        "relationship_type": relationship["type"],
        "date": date,
        "proposed_date": proposed_date,
        "date_basis": date_basis,
        "source_ids": relationship["sources"],
        "annotation_ids": linked_annotations,
    }

    if relationship.get("note"):
        entry["note"] = relationship["note"]

    entries.append(entry)

if errors:
    print("Validation failed:")
    for error in errors:
        print(" -", error)
    raise SystemExit(1)

output = {
    "schema_version": 1,
    "description": (
        "Derived broadcast and source-variant index built from "
        "relationships.json. Source records and track data remain "
        "in their original collections."
    ),
    "broadcasts": entries,
}

destination = DATA / "broadcasts.json"
destination.write_text(
    json.dumps(output, indent=2, ensure_ascii=False) + "\n"
)

print(f"Wrote {destination}")
print(f"Entries: {len(entries)}")
print("Relationship types:")
for kind in sorted({entry['relationship_type'] for entry in entries}):
    count = sum(entry["relationship_type"] == kind for entry in entries)
    print(f"  {kind}: {count}")
print("Source references validated:", sum(len(e["source_ids"]) for e in entries))
print("Annotation references validated:", sum(len(e["annotation_ids"]) for e in entries))
