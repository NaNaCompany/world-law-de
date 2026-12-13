# NaNa Law Library — Germany

Country repository for original-language German legislation, connected to the
[NaNa Law Library](https://nanalab.kr/world-law-portal/).

This repository contains1600 selected official-source German snapshots. Metadata types: 436 act, 710 ordinance, 142 official-notice, 288 official-decree, 7 ordinance-annex, 1 statutory-bylaw, 3 official-source-heading, 6 official-procedural-rule, 7 official-procedural-annex. The official portal supplies non-authentic consolidated versions. This is a partial text archive; national completeness, present legal force and authoritative promulgation are not certified.

New documents will be grouped by their verified official legal type. German acts
and regulations will retain their original titles and text. Original German wording is retained; interfaces do not translate it. PDF downloads, images, OCR and private legal commentary are not provided. Separate machine translations, when available, remain in their own repositories.

Each published document must identify its official source, edition, scope,
reuse basis, applicable conditions, and transformation notice. Original legal
texts and site code have separate rights; this repository does not claim a
blanket licence over third-party material.

Only independently checked, explicitly approved source batches may be published.
Collection counts do not establish national completeness or current legal force.


Build: `python scripts/build_site.py`; checks: `python scripts/validate_site.py`. Source XML and ZIP receipts remain outside this public repository. Public metadata records immutable source hashes, XML build dates, actual retrieval times and source URLs; `Ausfertigung` is not reported as commencement. Rebuilds preserve all original snapshot pages and publisher integrations.

The initial100-record catalog is permanently preserved at `catalog-shards/de-initial-20261213-batch1.json`. Its exact bytes and source-record prefix are checked on every build. Future metadata uses separately verified immutable catalog shards; consumers must retain earlier catalog pins.

Additional500 reviewed records are preserved in `catalog-shards/de-20261213-batch2.json`; the initial100-record catalog remains byte-identical. Current complete source metadata is in `additions-catalog.json` and `document-manifest.json`.

The next500 reviewed records are separately fixed at `catalog-shards/de-20261213-batch3.json`. All earlier600 record and original page bytes and both older immutable catalogs are preserved. Separate statutory annex/bylaw pages link their actual governing/adopting official instrument; no edition equivalence or current force is inferred.

The fourth500-record catalog is immutable at `catalog-shards/de-20261213-batch4.json`. Earlier1100 law pages/records and all three older catalogs remain unchanged. Three official XML records supply only factual headings/citations, with no underlying text reproduced or rights certification for missing text. Other source-only excerpts are separately disclosed. Parliamentary/court procedures and annexes retain exact official authority references; no parent-edition equality is inferred.

There are1600 distinct official-source snapshots and12 additional corrected text-only processing renderings. Corrections do not assert legal amendments or fresh official retrievals. Older rendering bytes remain available and immutable. See `content/semantic-layout-review.json` and `catalog-shards/de-rendering-v2-20261213.json`.

Batch5 adds500 official-source records:492 retained normative bodies and8 excerpts, including1 factual-only heading. Totals2100 distinct source identities/2112 immutable rendering records/2117 HTML pages. Previous12 processing corrections remain distinct from legal amendments. See the immutable batch5 catalog and source-bound semantic review.
