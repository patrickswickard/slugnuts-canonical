#!/usr/bin/env python3

import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
REPORTS = BASE / "reports"

def load(filename):
    return json.loads((DATA / filename).read_text())

catalog = load("broadcasts.json")["broadcasts"]
sources = load("source-index.json")["records"]
annotations = load("annotations.json")["annotations"]

source_by_id = {s["id"]: s for s in sources}
annotation_by_id = {a["id"]: a for a in annotations}

lines = [
    "# Showroom Lugnuts — Source and Broadcast Audit",
    "",
    "Generated from `broadcasts.json`, `source-index.json`, and `annotations.json`.",
    "",
    "Source dates are reproduced as extracted; they are not silently replaced by relationship dates.",
    "",
    f"- Catalog entries: {len(catalog)}",
    f"- Indexed source records: {len(sources)}",
    f"- Annotation records: {len(annotations)}",
    "",
]

for entry in sorted(
    catalog,
    key=lambda e: (
        e["date"] or e["proposed_date"] or "9999-99-99",
        e["id"],
    ),
):
    date_label = entry["date"] or (
        f"{entry['proposed_date']} (proposed)"
        if entry["proposed_date"]
        else "Date unknown"
    )

    lines.extend([
        "---",
        "",
        f"## {date_label} — `{entry['id']}`",
        "",
        f"- Relationship: `{entry['relationship_type']}`",
        f"- Date basis: `{entry['date_basis']}`",
        f"- Sources: {len(entry['source_ids'])}",
    ])

    if entry.get("note"):
        lines.extend(["- Note: " + entry["note"]])

    lines.extend(["", "### Source records", ""])

    for source_id in entry["source_ids"]:
        source = source_by_id[source_id]
        lines.append(f"#### `{source_id}`")
        lines.append(f"- Extracted date: {source.get('date') or 'None'}")
        lines.append(f"- Collection: `{source['collection']}`")
        lines.append(f"- Track count: {source['track_count']}")

        incomplete = source.get("incomplete_track_positions", [])
        lines.append(
            "- Incomplete track positions: "
            + (", ".join(map(str, incomplete)) if incomplete else "None")
        )
        lines.append(f"- Empty HTML rows: {source.get('empty_row_count', 0)}")

        if source.get("page_title"):
            lines.append(f"- Page title: {source['page_title']}")

        lines.append("")

    linked = entry.get("annotation_ids", [])
    if linked:
        lines.extend(["### Linked annotations", ""])
        for annotation_id in linked:
            annotation = annotation_by_id[annotation_id]
            lines.append(
                f"- **`{annotation_id}`** "
                f"({annotation['category']}; {annotation['status']})"
            )
            if annotation.get("note"):
                lines.append(f"  - {annotation['note']}")
        lines.append("")

REPORTS.mkdir(parents=True, exist_ok=True)
destination = REPORTS / "source-broadcast-audit.md"
destination.write_text("\n".join(lines).rstrip() + "\n")

print(f"Wrote {destination}")
print(f"Broadcast entries: {len(catalog)}")
print(f"Source records available: {len(sources)}")
print(f"Annotations available: {len(annotations)}")
