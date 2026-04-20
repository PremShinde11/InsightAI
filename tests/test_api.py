"""
Test suite for the PrivateAnalytics API.
Tests preprocessing and anomaly detection logic without requiring LM Studio.
"""

import io
import json

import numpy as np
import pandas as pd
import pytest

from app.models.schemas import AnomalyMethod, FileFormat
from app.services.anomaly import detect_anomalies
from app.services.preprocessing import (
    compute_summary,
    load_dataframe,
    summarize_for_llm,
)
from app.utils.helpers import detect_format, parse_json_list_field


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def sample_df():
    # 20-row dataset so z-score outliers (|z|>3) are detectable
    rng = np.random.default_rng(42)
    ages    = rng.integers(25, 45, 19).tolist() + [300]      # 300 → extreme outlier
    salaries = rng.integers(50000, 80000, 19).tolist() + [-99999]  # extreme outlier
    depts   = (["HR", "IT", "Finance"] * 7)[:20]
    scores  = rng.uniform(70, 95, 20).tolist()
    return pd.DataFrame({
        "age":    ages,
        "salary": salaries,
        "dept":   depts,
        "score":  scores,
    })


@pytest.fixture
def csv_bytes(sample_df):
    buf = io.StringIO()
    sample_df.to_csv(buf, index=False)
    return buf.getvalue().encode()


@pytest.fixture
def json_bytes(sample_df):
    return sample_df.to_json(orient="records").encode()


# ── Preprocessing ─────────────────────────────────────────────────────────────

class TestLoadDataframe:
    def test_load_csv(self, csv_bytes, sample_df):
        df = load_dataframe(csv_bytes, FileFormat.csv)
        assert isinstance(df, pd.DataFrame)
        assert len(df) == len(sample_df)
        assert "age" in df.columns

    def test_load_json_records(self, json_bytes, sample_df):
        df = load_dataframe(json_bytes, FileFormat.json)
        assert isinstance(df, pd.DataFrame)
        assert len(df) == len(sample_df)

    def test_load_json_dict(self):
        data = json.dumps({"a": [1, 2, 3], "b": [4, 5, 6]}).encode()
        df   = load_dataframe(data, FileFormat.json)
        assert list(df.columns) == ["a", "b"]
        assert len(df) == 3

    def test_invalid_format(self, csv_bytes):
        with pytest.raises(ValueError):
            load_dataframe(csv_bytes, "parquet")  # type: ignore


class TestComputeSummary:
    def test_basic_shape(self, sample_df):
        s = compute_summary(sample_df)
        assert s.rows == len(sample_df)
        assert s.columns == 4

    def test_numeric_stats_present(self, sample_df):
        s = compute_summary(sample_df)
        age_stats = s.column_stats["age"]
        assert age_stats.mean is not None
        assert age_stats.std  is not None

    def test_categorical_top_values(self, sample_df):
        s = compute_summary(sample_df)
        dept_stats = s.column_stats["dept"]
        assert dept_stats.top_values is not None
        assert "IT" in dept_stats.top_values

    def test_missing_values(self):
        df = pd.DataFrame({"x": [1, None, 3, None, 5]})
        s  = compute_summary(df)
        assert s.column_stats["x"].missing == 2
        assert s.column_stats["x"].missing_pct == 40.0

    def test_correlation_matrix(self, sample_df):
        s = compute_summary(sample_df)
        assert s.correlation_matrix is not None
        assert "age" in s.correlation_matrix

    def test_duplicate_rows(self):
        df = pd.DataFrame({"a": [1, 1, 2], "b": [3, 3, 4]})
        s  = compute_summary(df)
        assert s.duplicate_rows == 1


class TestSummarizeForLLM:
    def test_returns_string(self, sample_df):
        text = summarize_for_llm(sample_df)
        assert isinstance(text, str)
        assert "age" in text

    def test_focus_columns(self, sample_df):
        text = summarize_for_llm(sample_df, focus_columns=["age", "salary"])
        assert "age"    in text
        assert "salary" in text
        # dept should not appear
        assert "dept" not in text

    def test_correlations_included(self):
        df = pd.DataFrame({
            "x": list(range(20)),
            "y": list(range(20)),   # perfect correlation
        })
        text = summarize_for_llm(df)
        assert "x↔y" in text


# ── Anomaly Detection ─────────────────────────────────────────────────────────

class TestAnomalyDetection:
    def test_zscore_detects_outlier(self, sample_df):
        records = detect_anomalies(sample_df, AnomalyMethod.zscore)
        cols = {r.column for r in records}
        assert "age" in cols   # 200 should be flagged

    def test_iqr_detects_outlier(self, sample_df):
        records = detect_anomalies(sample_df, AnomalyMethod.iqr)
        assert any(r.column == "salary" for r in records)

    def test_both_methods(self, sample_df):
        records = detect_anomalies(sample_df, AnomalyMethod.both)
        methods = {r.method for r in records}
        assert "zscore" in methods
        assert "iqr"    in methods

    def test_column_filter(self, sample_df):
        records = detect_anomalies(sample_df, AnomalyMethod.both, columns=["age"])
        cols = {r.column for r in records}
        assert cols == {"age"}

    def test_no_anomalies_clean_data(self):
        df = pd.DataFrame({"v": [10.0, 11.0, 10.5, 10.8, 10.2, 11.1, 10.7]})
        records = detect_anomalies(df, AnomalyMethod.zscore)
        assert records == []

    def test_all_same_values_no_crash(self):
        df = pd.DataFrame({"v": [5, 5, 5, 5, 5]})
        records = detect_anomalies(df, AnomalyMethod.zscore)
        assert records == []

    def test_non_numeric_ignored(self):
        df = pd.DataFrame({"cat": ["a", "b", "c"], "num": [1.0, 2.0, 100.0]})
        records = detect_anomalies(df, AnomalyMethod.zscore, columns=["cat", "num"])
        for r in records:
            assert r.column == "num"


# ── Helpers ───────────────────────────────────────────────────────────────────

class TestHelpers:
    def test_detect_format_csv(self):
        assert detect_format("data.csv") == FileFormat.csv

    def test_detect_format_json(self):
        assert detect_format("data.JSON") == FileFormat.json

    def test_detect_format_unknown(self):
        from fastapi import HTTPException
        with pytest.raises(HTTPException):
            detect_format("data.xlsx")

    def test_parse_json_list_comma(self):
        result = parse_json_list_field("col1, col2, col3")
        assert result == ["col1", "col2", "col3"]

    def test_parse_json_list_array(self):
        result = parse_json_list_field('["col1","col2"]')
        assert result == ["col1", "col2"]

    def test_parse_json_list_none(self):
        assert parse_json_list_field(None) is None
