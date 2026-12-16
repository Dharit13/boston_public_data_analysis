# Boston Public Works

[Interactive briefing](https://dharit13.github.io/boston_public_data_analysis/public-works/) · [Written findings](boston-public-works-summary.md) · [Ticket statistics](outputs/pw_stats.json) · [Source audit](outputs/pw_dump_audit.json)

The September 1, 2026 snapshot covers Code Enforcement citation status times from June 14, 2008 through September 1, 2026. The full-year chart covers 2012–2025. Tickets, open caseload, work-zone entries, streetlights, snow routes and 311 requests each have their own counting unit.

## Counting rules

1. Use ticket number as the identity, falling back to case number when absent. Drop repeated combinations of identity, case number, code, status, status time and amount. Exclude an entire identity if any of its rows is void.
2. Use the earliest valid status timestamp as a proxy for issuance. The source timestamps have no offset and retain their supplied clock time. Some ticket numbers link to multiple case numbers or years. They remain grouped and are counted in the quality checks. This can undercount distinct citations. Open status uses the latest timestamp, with Open taking precedence on ties.
3. Count each ticket once per code family and use the first observed amount for each ticket and code. Families can overlap. Assessed fines do not establish collections. [The mapping](pw_code_table.json) groups codes by subject. Unknown codes fall into Other. ZIP-based area labels are approximations.
4. Keep every work-zone row in the category and neighborhood charts. A permit string can occur at multiple sites and can have conflicting categories. Count distinct nonblank permit strings separately. Flag blank values and apparent placeholders such as SINKHOLE, STATE PERMIT and EMER- followed by zeroes or no digits. The frozen date is tied to the release's SHA-256 digest. Later downloads record a retrieval date and digest in a sibling metadata file. Other cached files without matching metadata have an unknown retrieval date.
5. Streetlight points are a 2016 inventory. Count each snow-route row as a segment and count distinct street names separately. [The 311 briefing](../311-service-requests/boston-311-summary.md) supplies the comparison values.

## Source files

| Filename | City resource |
| --- | --- |
| `pw-code-enforcement-violations.csv` | [Code Enforcement violations](https://data.boston.gov/api/3/action/resource_show?id=90ed3816-5e70-443c-803d-9a71f44470be) |
| `pw-active-work-zones.csv` | [Active work zones](https://data.boston.gov/api/3/action/resource_show?id=36fcf981-e414-4891-93ea-f5905cec46fc) |
| `pw-streetlight-locations.csv` | [Streetlight locations](https://data.boston.gov/api/3/action/resource_show?id=c2fcc1e3-c38f-44ad-a0cf-e5ea2a6585b5) |
| `pw-snow-emergency-routes.csv` | [Snow emergency routes](https://data.boston.gov/api/3/action/resource_show?id=a7a4ca31-f0fe-451d-be73-89fcc52ea0d2) |

## Reproduce

Use Python 3.11 or newer with an installed IANA time-zone database. Run from this directory after rebuilding 311 if its source changed. Set `BOSTON_DATA_DIR` to use a source folder other than `~/Downloads`. Scripts retrieve missing files from the City. A fresh download can differ from this frozen release.

```sh
python3 audit_pw_dump.py
python3 analyze_public_works.py
python3 publish.py
python3 -m unittest discover -v
python3 publish.py --check
```

The tests include synthetic fixtures and optional checks against a downloaded citation file. The page, charts and written findings are generated from the two JSON files in `outputs`. The default code-family table is tracked. Use `python3 build_pw_code_table.py` when reviewing a new release with new codes.

For an isolated replay, set `BOSTON_ANALYSIS_OUT` to a separate directory for both 311 and Public Works. The analysis looks there first for the 311 comparison and otherwise uses the tracked 311 output. Publication writes below that directory. The check command compares the result against the tracked briefing. Review source dates and category changes before publishing a later release.

The [standalone TSX preview](canvases/boston-public-works.canvas.tsx) uses the same chart data as the page. After publishing to the tracked docs directory, regenerate it with `python3 ../scripts/publish_canvases.py --project public-works`. Add `--check` to verify it without writing.
