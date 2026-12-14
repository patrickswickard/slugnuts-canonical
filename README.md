# Showroom Lugnuts — Canonical Playlist Archive

A source-preserving reconstruction of the Showroom Lugnuts playlist archive.

## Scope

This workspace covers raw playlist files, recovered published HTML, later Git playlist pages, broadcast relationships, and historical annotations. Other website content is outside the current scope.

## Structure

- `sources/source-manifest.json` — inventory of 331 source files.
- `data/` — extracted playlists, source index, relationships, annotations, and derived broadcast catalog.
- `reports/` — source comparison and broadcast audit reports.
- `scripts/` — broadcast builder, audit report builder, and archive validator.

## Validation

Run from this directory:

```bash
python3 scripts/build_broadcasts.py
python3 scripts/build_audit_report.py
python3 scripts/validate_archive.py
```

The current validator checks manifest/index consistency, recorded hashes, relationships, broadcast and annotation references, intentional exclusions, duplicate memberships, and the audit report. It does not rehash original source files.

## Reproducibility limits

The original extraction tooling has not been located. The extracted JSON files and source comparison report are preserved artifacts and cannot currently be regenerated using the three included scripts alone.

## Preservation

Keep original source files unchanged. Preserve source-specific values and provenance. Do not infer broadcast identity from date alone, silently replace source dates with proposed dates, or resolve discrepancies without evidence. Confirmed corrections and unresolved variants must remain distinguishable.

## Preserved original source files

The original raw and recovered source directory is preserved under:

`sources/originals/slugnuts/`

The Git playlist sources remain in the separate Git repository.

The manifest's `source_roots` point to these active source locations.
The former USB paths are retained in `original_source_roots` as
historical provenance.

All 331 inventoried source files were checked against the manifest's
recorded byte counts and SHA-256 digests after relocation. All 331
verified successfully with zero errors.

The original USB `slugnuts` directory is therefore a redundant copy
of the preserved raw and recovered material. Do not confuse this with
the separate Git repository, which remains an active source location.
