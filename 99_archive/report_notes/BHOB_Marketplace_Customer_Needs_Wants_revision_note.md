# BHOB Marketplace and Customer Needs/Wants Mapping Revision Note

Date: 2026-05-17

## Scope

This revision updates Report 2 only: `Marketplace and Customers' Needs/Wants Mapping`. It does not revise Report 1 and does not create the final digital marketing strategy or implementation roadmap.

## What Changed

- Rebuilt the report generator so the notebook, LaTeX source, figures, supporting CSVs, and PDF remain reproducible.
- Removed small image-based matrix figures from the report body and replaced them with readable LaTeX tables and standard charts.
- Replaced the crowded marketing information needs scatterplot with a clean ranked horizontal bar chart. Bars show priority, color shows confidence, and compact labels show `P/E/Confidence`.
- Added a captured-comments-by-content-category chart to make the content reaction section more readable.
- Added a readable content reaction summary table that separates post supply, available TikTok view rows, median TikTok visibility, and captured comments.
- Simplified main-body tables and moved fuller matrices to appendix/CSV outputs.
- Cleaned chart list and table labels so chart titles and section names are client-readable.
- Added explicit interpretation caveats for TikTok views, including The Body Shop Indonesia visibility caveats and the transferable lesson for BHOB.
- Preserved the evidence boundary: aggregate/anonymized analysis only, no individual OSINT, no profile inspection, no sensitive-attribute inference, no identity linking, and no usernames/handles in outputs.

## Final Polish Fixes

- Split Appendix 14.1 into three readable tables:
- Table 14.1A: Need and Evidence.
- Table 14.1B: Trust, Barrier, and Content Mapping.
- Table 14.1C: BHOB Implication.
- Added landscape longtables for wide appendix tables to prevent crushed columns.
- Reduced appendix duplication by removing the duplicate appendix content reaction table; the readable content reaction summary remains in the main body.
- Reviewed appendix tables and kept PDF columns focused on useful client-facing information.
- Added custom table widths and safer line-breaking for slashes, long labels, and filenames.
- Added stronger LaTeX hyphenation controls: `\hyphenpenalty`, `\exhyphenpenalty`, `\sloppy`, and landscape table handling.
- Wrapped long chart labels and cleaned the Marketing Information Needs chart so it is readable without zooming.
- Redacted handle-like creator mentions from generated report labels and tables.

## Outputs Updated

- `01_outputs/reports/latex/BHOB_Marketplace_Customer_Needs_Wants_Mapping.tex`
- `01_outputs/reports/latex/BHOB_Marketplace_Customer_Needs_Wants_Mapping.pdf`
- `02_code/notebooks/BHOB_Marketplace_Customer_Needs_Wants_Mapping_Analysis.ipynb`
- `02_code/notebooks/build_marketplace_needs_wants_notebook.py`
- `01_outputs/reports/figures/marketplace_needs_wants/`
- `01_outputs/reports/BHOB_Marketplace_Customer_Needs_Wants_Methodology.md`

## Validation

- Notebook executed successfully with no error outputs.
- PDF compiled successfully from a Linux temp build directory and was copied back to the report folder.
- `qpdf --check` passed.
- `mutool info` reported 52 pages and 32 embedded images.
- Figure reference QC passed: 32 figure files, 32 LaTeX figure references, 0 missing references.
- Appendix table QC passed for split Appendix 14.1 labels, landscape table presence, and absence of stale matrix-image tables.
- Removed stale matrix-image artifacts: `content_reaction_matrix.png`, `platform_role_matrix_visual.png`, `competitor_learning_matrix.png`, and `marketing_information_needs_priority_matrix.png` are not referenced or present in the regenerated figure folder.
- Label artifact QC passed for known problematic patterns, including `{}` artifacts.
- Forbidden overclaim phrase QC passed for: `all Indonesian consumers`, `the market proves`, `definitively`, and `customers always`.
- Required caveats are present for TikTok view interpretation, The Body Shop visibility context, marketplace metadata context-only use, and Report 2's market-requirements-map role.
- Handle-like pattern QC passed after redaction of generated report labels and tables.

## Notes

- The PDF compiles and validates successfully. Remaining LaTeX warnings are non-blocking underfull spacing warnings caused by wrapped table text.
- Remaining analytical limitations are unchanged: no new data was collected, BHOB-specific customer-language evidence remains low-sample, Instagram post-level engagement remains unavailable, and TikTok views remain visibility/attention signals only.
- Report 2 remains distinct from Report 1: it maps marketplace requirements, platform roles, proof needs, barriers, and information needs rather than customer archetypes.
- Status: ready for final client-style review.
