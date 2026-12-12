from pathlib import Path

import pytest

import main


def sample_settings():
    return {
        "날짜열": "날짜",
        "분류열": "과목",
        "수치열": "시간",
        "최댓값": 600,
    }


def test_maximum_value_is_included_and_values_above_it_are_rejected():
    settings = sample_settings()
    rows = [
        {"날짜": "2026-01-01", "과목": "수학", "시간": "600"},
        {"날짜": "2026-01-02", "과목": "수학", "시간": "601"},
    ]

    kept, discarded = main.정제(rows, settings)

    assert kept == [("2026-01-01", "수학", 600)]
    assert discarded == {
        "수치가 비어 있음": 0,
        "숫자가 아님": 0,
        "범위 밖": 1,
        "중복 행": 0,
    }


def test_exact_duplicate_is_discarded_but_distinct_order_is_kept():
    settings = sample_settings()
    rows = [
        {"날짜": "2026-01-01", "과목": "수학", "시간": "100"},
        {"날짜": "2026-01-01", "과목": "수학", "시간": "100"},
        {"날짜": "2026-01-01", "과목": "수학", "시간": "120"},
    ]

    kept, discarded = main.정제(rows, settings)

    assert kept == [
        ("2026-01-01", "수학", 100),
        ("2026-01-01", "수학", 120),
    ]
    assert discarded["중복 행"] == 1


def test_reading_missing_file_surfaces_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        main.읽기(str(tmp_path / "missing.csv"))


def test_study_time_data_has_expected_diagnostics():
    settings = {
        "파일": str(Path(__file__).parent / "data" / "공부시간.csv"),
        "날짜열": "날짜",
        "분류열": "과목",
        "수치열": "시간",
        "최댓값": 600,
    }
    rows = main.읽기(settings["파일"])
    kept, discarded = main.정제(rows, settings)

    assert len(rows) == 102
    assert len(kept) == 98
    assert discarded == {
        "수치가 비어 있음": 4,
        "숫자가 아님": 0,
        "범위 밖": 0,
        "중복 행": 0,
    }
