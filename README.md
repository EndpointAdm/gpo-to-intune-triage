# GPO to Intune Triage

Offline GPMC Group Policy report XML to Intune migration triage CSV/Markdown — heuristic buckets, no tenant needed.

By EndpointAdm. Offline tool: **no Microsoft tenant, no credentials, no network calls.** Python 3 standard library only.

## What it does

Parses a Group Policy Management Console (GPMC) report XML export and lists every Policy/Setting with category, state, a clearly-labeled heuristic MDM-support bucket, a suggested route (Settings Catalog, ADMX ingestion, platform script, retire), and blank decision/owner/pilot-evidence fields for the human migration record.

## Run

```bash
python3 gpo_triage.py examples/sample-gpo-report.xml --csv triage.csv --md triage.md
```

Exit codes and options: `python3 <tool>.py --help` (see file in this repo).

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Honest limitations

Buckets are keyword heuristics, **not** Microsoft Group Policy Analytics. A 'Likely supported' bucket does not prove an equivalent setting exists or behaves identically. Verify every setting in Settings Catalog / Group Policy Analytics, pilot ring first, and keep rollback (unlink last) planned.

Not live-tenant tested. Adapt to your environment, pilot ring first, and verify against current Microsoft Learn guidance before production use.
