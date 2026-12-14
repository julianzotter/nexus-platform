# Independent QA · NEXUS c’t Knowledge Orbit v2.0

Status: PASS within the explicitly tested offline scope. Review date: 2026-12-14.

## Tested frozen inputs

| Item | SHA-256 |
| --- | --- |
| Application | `d78a2f0090342eff2a07d635595fb53d886c89f29b48e9deb5c7fa6561590c56` |
| Projected data | `2f72fb73197cbb7e8391c567db008e4fd3f360dc31656813f37093e26d81bbca` |
| Artifact builder | `d04f63d93a1b1aa6b7eecc6fd74ed06c0f384adf3d8e5a6a71a32c28c1ac5ce5` |
| Private standalone HTML | `6436379ee5fc7359faee9097b56b8e317e4433f05d47e4fc65b1c4470712fe94` |
| Public review HTML | `69a996b562f09e44eea3ac16f2a6a0a4f04ffd845b6a9ba623c65f17e79c7260` |

## Executed independent tests

| Suite | Actual result | Scope |
| --- | --- | --- |
| `review_core.test.js` | 30/30 PASS | Pure search/filter/sort/URL/CSV/graph logic; static offline/CSP/responsive patterns |
| `review_graph_actual.test.js` | 25/25 PASS | Actual 1,462-record dataset; 401 focus records; all 10 topic, 14 brand, 6 usecase and 26 issue filters; 100-article graph cap; long/original IDs |
| `review_app_bootstrap.test.js` | 24/24 PASS | Application bootstrap/navigation/pagination/detail rendering using deliberately minimal DOM and renderer doubles; all real record details; localStorage/Canvas error paths |
| `review_data.py` | 15/15 PASS | Original CSV identity/provenance reconciliation; source hashes; complete graph endpoint checks; JSON escaping; CSV roundtrip; actual built private/public artifacts and private-reference removal |
| Total | 94/94 PASS | Defined test cases, not a confidence score or unrestricted product certification |

Commands run from the project parent directory:

```text
node orbit_hub/tests/review_core.test.js
node orbit_hub/tests/review_graph_actual.test.js
node orbit_hub/tests/review_app_bootstrap.test.js
python3 orbit_hub/tests/review_data.py
```

Each suite writes a corresponding `review_*_results.json` with the tested input hashes and named results. The separate `review_source_baseline.py` audit also matched all four available provider SHA-256 values and all five source-file sizes; the fifth source has a locally computed hash but no provider hash.

## Source and data findings

- All 81 curated source rows retain their focus IDs, exact original article-ID namespace/value pairs, URLs and editorial priorities. All 67 legacy archive IDs are now searchable and visible in the inspector.
- All 1,452 original catalog row IDs remain attributable. Two duplicated catalog article IDs deliberately consolidate, retaining both original row locators and conflicting page variants. Twelve unmatched curated candidates remain separate. Therefore 1,462 index records must not be described as 1,462 unique verified articles.
- All 5 loaded source hashes match the frozen bytes. Every record has source references with valid locators. All source/topic/brand/usecase graph endpoints exist. All 26 issue counts were independently recomputed.
- Evidence boundaries remain explicit: 1,381 metadata-only records, 79 prior-index paraphrases and 2 prior partial-PDF reviews. No new complete fulltext review or current live-URL verification is asserted. P0/P1/P2 and topic/usecase relations are editorial/derived.
- Every stored c’t softlink occurs in the source files and retains an unverified-current-availability status. Actual stored article/landing/external-target URLs use HTTP(S) without credentials, whitespace or control characters.
- Public HTML, JSON and CSV were compared to the current sanitizer output. The checked private Drive IDs, Drive/Docs locators and local paths are absent; SHA-based source pseudonyms remain consistent through record references and graph edges.

## Defects identified, corrected by the main implementation, and retested

1. CSV-formula bypass using leading LF/Unicode whitespace.
2. DEL control character accepted in URLs.
3. Unknown topic IDs could produce orphan graph edges.
4. Canvas fallback notice was overwritten by normal graph statistics.
5. Renderer-originated pause changes did not synchronize the UI button state.
6. Original archive IDs were preserved in JSON but missing from search, inspector and CSV.
7. Initial public sanitizer leaked Drive IDs through `drive_id`, `source_id`, record references and graph edges.
8. Graph sidebar described provenance edges although the displayed graph is a topic projection; text now distinguishes the provenance inspector.
9. Archive-page links were labeled as whole-issue links; distinct issue and archive-page actions now exist.

Main code and source data were not edited by this reviewer. Original archived third-party HTML was inspected as text, not executed.

## Boundaries still requiring a real user/browser check

- No real browser, pixel/layout rendering, screen-reader, mobile-device, Canvas-render or file-download interaction was exercised by this reviewer. DOM/renderer doubles are not a browser substitute.
- Responsive/reduced-motion/focus styles were inspected and checked as source patterns, not visually certified.
- Source websites, account authorization, current redirects, subscription access and external link liveness were not checked by these tests.
- The dashboard is a local read-only metadata/search/graph wrapper. No live RAG database, MCP server, LLM orchestration, cloud synchronization or engineering solver execution is proven by this review.
- Public-data checks are bounded to the observed fields, known private source identifiers and locator patterns; this report is not a universal privacy or licensing guarantee.

Source discovery is separately documented in `research/orbit_sources.md` and `research/orbit_sources.json`: three actual user orbit artifacts were hash-verified; discovery coverage was bounded, not an exhaustive Drive inventory.
