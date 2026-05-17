# BHOB Indonesian Customer Profiling Completion Note

Date: 2026-05-16

## Output Status

Report 1 is complete. Report 2 was not created.

## Files Created or Updated

- `01_outputs/reports/latex/BHOB_Indonesian_Customer_Profiling.tex`
- `01_outputs/reports/latex/BHOB_Indonesian_Customer_Profiling.pdf`
- `02_code/notebooks/BHOB_Indonesian_Customer_Profiling_Analysis.ipynb`
- `02_code/notebooks/build_customer_profiling_notebook.py`
- `01_outputs/reports/figures/customer_profiling/`
- `01_outputs/reports/BHOB_Indonesian_Customer_Profiling_Methodology.md`
- `01_outputs/final_datasets/BHOB_customer_profile_cluster_assignments.csv`
- `01_outputs/reports/BHOB_Indonesian_Customer_Profiling_completion_note.md`

## Execution Status

- Notebook generator ran successfully.
- Notebook execution via `nbconvert` completed successfully.
- LaTeX source was generated successfully.
- PDF compilation completed successfully through a temporary Linux build directory, then the PDF was copied back to the report folder.
- Direct `latexmk` inside the Windows-mounted report folder failed earlier because `pdflatex` could not create `DumpStack.log.tmp`; the temporary Linux build path avoids that mount-specific issue.

## Validation Summary

- Figures generated: 26 PNG files.
- Figures referenced in LaTeX: 25.
- Missing figure references: 0.
- PDF pages: 25.
- PDF validation: `qpdf --check` found no syntax or stream encoding errors.
- PDF metadata/page validation: `mutool info` read the PDF successfully and reported 25 pages.
- Cluster export rows: 1,395.
- Cluster count: 7.
- Archetype count: 7.
- Cluster export record types: `marketplace_review`, `social_comment`.
- Placeholder rows in cluster export: 0.
- Raw text or user identifier columns in cluster export: 0.
- Required report sections present: yes.
- Forbidden overclaim phrases found: 0.

## Archetypes Produced

- Authenticity-and-Delivery Proof Seeker
- Discovery-Driven Social Browser
- Herbal Sensory Utility Buyer
- Low-Involvement Functional Validator
- Premium Brand Delivery-Risk Buyer
- Routine-Safety Replenisher
- Skin-Fit Routine Evaluator

## Evidence Boundaries Confirmed

- `collection_target` rows were excluded from analysis.
- `marketplace_metadata` rows were excluded from customer-language analysis.
- Marketplace metadata was used only as proof-density context.
- Customer-language analysis used `marketplace_review` and `social_comment` rows only.
- Cluster assignment export intentionally excludes raw review/comment text.
- No usernames, user dossiers, user profile inspection, individual OSINT, sensitive-attribute inference, or identity linking were used.

## Key Limitations Carried Into The Report

- The dataset is public-platform evidence, not a statistically representative consumer survey.
- Competitor marketplace reviews dominate the customer-language evidence.
- BHOB-specific customer-generated evidence remains low-sample.
- Instagram and TikTok visibility is limited for some post dates and engagement metrics.
- Tokopedia includes some truncated review snippets.
- Clustering is interpretive and should support, not replace, analyst judgment.

## Failed or Missing Items

- No required charts are missing.
- No required report sections are missing.
- `pdfinfo` was not installed, so PDF validation used `qpdf` and `mutool` instead.

## Recommended Next Step

Proceed to Report 2 only when requested: Marketplace and Customers' Needs/Wants Mapping.
