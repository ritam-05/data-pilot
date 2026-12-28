from typing import List
from packages.shared.models import ColumnProfile, QualityReport


class DataQualityScorer:
    """
    Computes standardized data quality metrics from PySpark profiling output.
    """

    def evaluate(
        self,
        row_count: int,
        duplicate_rows: int,
        columns: List[ColumnProfile],
    ) -> QualityReport:
        if row_count == 0 or not columns:
            return QualityReport(
                completeness_score=0.0,
                uniqueness_score=0.0,
                overall_score=0.0,
                issues=["Dataset is empty."],
            )

        total_cells = row_count * len(columns)
        total_nulls = sum(col.null_count for col in columns)
        completeness = round(((total_cells - total_nulls) / total_cells) * 100.0, 2)

        uniqueness = round(((row_count - duplicate_rows) / row_count) * 100.0, 2)

        # Weighted composite score: 60% completeness, 40% uniqueness
        overall = round((completeness * 0.6) + (uniqueness * 0.4), 2)

        issues: List[str] = []
        if duplicate_rows > 0:
            issues.append(f"Detected {duplicate_rows} duplicate rows.")
        for col in columns:
            if col.null_percentage >= 20.0:
                issues.append(
                    f"Column '{col.name}' has high missing rate ({col.null_percentage}%)."
                )
            if col.distinct_count == 1 and row_count > 1:
                issues.append(f"Column '{col.name}' is constant (only 1 unique value).")

        return QualityReport(
            completeness_score=completeness,
            uniqueness_score=uniqueness,
            overall_score=overall,
            issues=issues,
        )
