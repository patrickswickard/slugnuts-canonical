#!/usr/bin/env python3

import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
SOURCES = BASE / "sources"
REPORT = BASE / "reports/source-broadcast-audit.md"

EXPECTED_EXCLUSIONS = {
    ("raw", "rawdone/foov"),
    ("raw", "rawdone/fram"),
}

def load(path):
    return json.loads(path.read_text())

errors = []

def check(condition, message):
    if not condition:
        errors.append(message)

manifest = load(SOURCES / "source-manifest.json")["source_files"]
index = load(DATA / "source-index.json")["records"]
relationships = load(DATA / "relationships.json")["relationships"]
broadcasts = load(DATA / "broadcasts.json")["broadcasts"]
annotations = load(DATA / "annotations.json")["annotations"]

manifest_by_id = {
    (r["collection"], r["path"]): r for r in manifest
}
index_by_id = {
    (r["collection"], r["source_path"]): r for r in index
}

missing = set(manifest_by_id) - set(index_by_id)
extra = set(index_by_id) - set(manifest_by_id)

check(missing == EXPECTED_EXCLUSIONS,
      f"Unexpected manifest/index exclusions: {sorted(missing)}")
check(not extra, f"Unexpected index records: {sorted(extra)}")

hash_mismatches = [
    key for key in set(manifest_by_id) & set(index_by_id)
    if manifest_by_id[key]["sha256"] != index_by_id[key]["sha256"]
]
check(not hash_mismatches, f"Source hash mismatches: {sorted(hash_mismatches)}")

source_ids = {r["id"] for r in index}
relationship_ids = {r["id"] for r in relationships}
broadcast_ids = {r["id"] for r in broadcasts}
annotation_ids = {r["id"] for r in annotations}

assigned_sources = [
    source_id
    for relationship in relationships
    for source_id in relationship["sources"]
]

check(set(assigned_sources) == source_ids,
      "Relationship source assignments do not match indexed sources")
check(len(assigned_sources) == len(set(assigned_sources)) + 2,
      "Unexpected duplicate source memberships")

for relationship in relationships:
    unknown = set(relationship["sources"]) - source_ids
    check(not unknown,
          f"{relationship['id']} has unknown sources: {sorted(unknown)}")

check(broadcast_ids == relationship_ids,
      "Broadcast IDs do not match relationship IDs")

for broadcast in broadcasts:
    unknown_sources = set(broadcast["source_ids"]) - source_ids
    unknown_annotations = set(broadcast["annotation_ids"]) - annotation_ids
    check(not unknown_sources,
          f"{broadcast['id']} has unknown sources: {sorted(unknown_sources)}")
    check(not unknown_annotations,
          f"{broadcast['id']} has unknown annotations: {sorted(unknown_annotations)}")

manifest_source_ids = {
    f"{r['collection']}:{r['path']}" for r in manifest
}

for annotation in annotations:
    if "sources" not in annotation:
        continue
    unknown = set(annotation["sources"]) - manifest_source_ids
    check(not unknown,
          f"{annotation['id']} has unknown manifest sources: {sorted(unknown)}")

check(REPORT.is_file() and REPORT.stat().st_size > 0,
      "Audit report is missing or empty")

print(f"Manifest records:       {len(manifest)}")
print(f"Indexed sources:        {len(index)}")
print(f"Intentional exclusions: {len(missing)}")
print(f"Relationships:          {len(relationships)}")
print(f"Broadcast entries:      {len(broadcasts)}")
print(f"Annotations:            {len(annotations)}")
print(f"Duplicate memberships:  {len(assigned_sources) - len(set(assigned_sources))}")
print(f"Audit report:           {'present' if REPORT.is_file() else 'missing'}")

if errors:
    print("\nVALIDATION FAILED")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)

print("\nVALIDATION PASSED")
