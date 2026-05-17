# BHOB Indonesian Customer Profiling Revision Note

Date: 2026-05-17

## Revision Status

Report 1 has been revised and is ready for review. Report 2 was not created.

## Files Updated

- `01_outputs/reports/latex/BHOB_Indonesian_Customer_Profiling.tex`
- `01_outputs/reports/latex/BHOB_Indonesian_Customer_Profiling.pdf`
- `02_code/notebooks/BHOB_Indonesian_Customer_Profiling_Analysis.ipynb`
- `02_code/notebooks/build_customer_profiling_notebook.py`
- `01_outputs/reports/figures/customer_profiling/`
- `01_outputs/reports/BHOB_Indonesian_Customer_Profiling_Methodology.md`
- `01_outputs/final_datasets/BHOB_customer_profile_cluster_assignments.csv`
- `01_outputs/reports/BHOB_Indonesian_Customer_Profiling_revision_note.md`

## What Was Revised

- Expanded the executive summary into clear business takeaways plus a high-level "So what?" synthesis for BHOB.
- Added clearer differentiation across the seven archetypes while preserving the k=7 clustering result.
- Reframed overlapping persona logic into distinct motivations: delivery/packaging reliability, original/authentic assurance, skin/product suitability, low-effort validation, sensory/ritual utility, discovery browsing, and routine replenishment.
- Added detailed persona sections with core motivation, dominant evidence source, language signals, trust triggers, purchase anxieties, content/proof needs, BHOB implication, and confidence level.
- Expanded interpretation below major chart groups so each chart answers a business question and includes caution on interpretation.
- Added a dedicated "What This Means for BHOB" synthesis table in the Implications section.
- Expanded methodology detail in both the report and methodology companion note, covering inclusion/exclusion, mixed-language preprocessing, stopword handling, sentiment normalization/scoring, TF-IDF, categorical encoding, KMeans evaluation, elbow/silhouette use, and clustering caution.
- Added explicit clustering caution because the selected silhouette score is modest and customer needs naturally overlap.
- Cleaned readable display labels for themes, trust signals, complaints, record types, brands, platforms, and sentiment labels.
- Improved appendix readability by splitting cluster details into summary and signal tables.

## Notebook and PDF Status

- Notebook generator rerun: yes.
- Notebook execution via `nbconvert`: successful.
- LaTeX source regenerated: successful.
- PDF compilation: successful using a temporary Linux build directory, then copied back to the report folder.
- Direct compilation in the Windows-mounted report folder is still avoided because earlier `pdflatex` runs could not create `DumpStack.log.tmp` there.

## Output Metrics

- Revised PDF pages: 36.
- Figures generated: 26 PNG files.
- Figures referenced in the report: 25.
- Missing figure references: 0.
- Cluster export rows: 1,395.
- Cluster count preserved: 7.
- Archetype count after revision: 7.

## Revised Archetypes

- Authenticity-and-Delivery Proof Seeker
- Discovery-Driven Social Browser
- Herbal Sensory Utility Buyer
- Low-Involvement Functional Validator
- Premium Brand Delivery-Risk Buyer
- Routine-Safety Replenisher
- Skin-Fit Routine Evaluator

No clusters were merged. The previous overlapping persona framing was renamed and reframed so each archetype has a clearer business meaning and distinct proof need.

## Quality Checks Completed

- `qpdf --check` found no PDF syntax or stream encoding errors.
- `mutool info` opened the PDF and confirmed 36 pages.
- Notebook remains valid JSON and executed successfully.
- All figure paths referenced by LaTeX resolve.
- No username, individual OSINT, individual profiling, sensitive-attribute inference, or identity-linking content was added.
- Cluster export includes only `marketplace_review` and `social_comment` rows.
- `collection_target` rows are not treated as evidence.
- `marketplace_metadata` rows are not treated as customer-language evidence.
- Raw text and user identifier columns are excluded from the cluster export.
- Major claims remain evidence-grounded and confidence-framed.
- Raw underscore label artifacts such as `shipping_packaging` and `safety_skin_sensitivity` were cleaned in report display.

## Remaining Limitations

- The analysis is qualitative public digital observation, not a statistically representative survey.
- Competitor marketplace evidence is stronger than BHOB-specific customer evidence.
- BHOB-specific customer-language evidence remains sparse and must be treated as low-sample.
- Social comments show discovery and reaction more than post-purchase satisfaction.
- Marketplace reviews are richer for customer anxieties but still reflect visible public-platform evidence only.
- The selected clustering solution has modest separation; personas are interpretive archetypes, not hard market segments.

## Recommended Next Step

Proceed to Report 2, Marketplace and Customers' Needs/Wants Mapping, only when requested.
