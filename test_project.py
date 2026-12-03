from pathlib import Path

import pytest

import main


def sample_settings():
    return {
        "날짜열": "날짜",
        "분류열": "분류",
        "수치열": "수치",
        "최댓값": 80000,
    }


def test_maximum_value_is_included_and_values_above_it_are_rejected():
    settings = sample_settings()
    rows = [
        {"날짜": "2026-01-01", "분류": "치킨", "수치": "80000"},
        {"날짜": "2026-01-02", "분류": "치킨", "수치": "80001"},
    ]

    kept, discarded = main.정제(rows, settings)

    assert kept == [("2026-01-01", "치킨", 80000)]
    assert discarded == {
        "수치가 비어 있음": 0,
        "숫자가 아님": 0,
        "범위 밖": 1,
        "중복 행": 0,
    }


def test_exact_duplicate_is_discarded_but_distinct_order_is_kept():
    settings = sample_settings()
    rows = [
        {"날짜": "2026-01-01", "분류": "치킨", "수치": "10000"},
        {"날짜": "2026-01-01", "분류": "치킨", "수치": "10000"},
        {"날짜": "2026-01-01", "분류": "치킨", "수치": "12000"},
    ]

    kept, discarded = main.정제(rows, settings)

    assert kept == [
        ("2026-01-01", "치킨", 10000),
        ("2026-01-01", "치킨", 12000),
    ]
    assert discarded["중복 행"] == 1


def test_reading_missing_file_surfaces_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        main.읽기(str(tmp_path / "missing.csv"))


def test_delivery_data_has_expected_diagnostics():
    settings = {
        "파일": str(Path(__file__).parent / "data" / "배달주문.csv"),
        "날짜열": "날짜",
        "분류열": "음식종류",
        "수치열": "금액",
        "최댓값": 80000,
    }
    rows = main.읽기(settings["파일"])
    kept, discarded = main.정제(rows, settings)

    assert len(rows) == 105
    assert len(kept) == 88
    assert discarded == {
        "수치가 비어 있음": 4,
        "숫자가 아님": 0,
        "범위 밖": 0,
        "중복 행": 13,
    }
