from pathlib import Path

import pandas as pd


ROOT = Path.cwd()
SOCIAL_CSV = ROOT / "01_outputs/final_datasets/BHOB_raw_social_posts_template.csv"
COMMENTS_CSV = ROOT / "01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv"
WORKBOOKS = [
    ROOT / "01_outputs/workbooks/BHOB_Digital_Market_Observation_Spreadsheet.xlsx",
    ROOT / "01_outputs/workbooks/BHOB_Digital_Market_Observation_Spreadsheet_updated.xlsx",
]


def sync_workbook(workbook_path: Path) -> None:
    social = pd.read_csv(SOCIAL_CSV, dtype=str).fillna("")
    comments = pd.read_csv(COMMENTS_CSV, dtype=str).fillna("")
    with pd.ExcelWriter(
        workbook_path,
        engine="openpyxl",
        mode="a",
        if_sheet_exists="replace",
    ) as writer:
        social.to_excel(writer, sheet_name="raw_social_posts", index=False)
        comments.to_excel(writer, sheet_name="raw_comments_reviews", index=False)


def main() -> None:
    for workbook_path in WORKBOOKS:
        sync_workbook(workbook_path)
        print(f"synced {workbook_path}")


if __name__ == "__main__":
    main()
