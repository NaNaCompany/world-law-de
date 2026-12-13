# NaNa Law Library — Germany

Country repository for original-language German legislation, connected to the
[NaNa Law Library](https://nanalab.kr/world-law-portal/).

This repository contains1100 selected official-source German legislative snapshots. Metadata types: 318 act, 546 ordinance, 113 official-notice, 115 official-decree, 7 ordinance-annex, 1 statutory-bylaw. The official portal supplies non-authentic consolidated versions. This is a partial text archive; national completeness, present legal force and authoritative promulgation are not certified.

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
