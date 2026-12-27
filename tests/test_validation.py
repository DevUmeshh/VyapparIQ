from io import BytesIO

from validation import validate_and_clean_csv


def test_valid_dataset_is_cleaned():
    raw = b"Date,Item_Name,Category,Amount_INR\n2026-09-01, Rice , Grocery ,1200\n"
    result = validate_and_clean_csv(BytesIO(raw))
    assert result.valid
    assert result.valid_rows == 1
    assert result.cleaned_data.iloc[0]["Category"] == "Grocery"


def test_missing_column_is_reported():
    result = validate_and_clean_csv(b"Date,Item_Name,Category\n2026-09-01,Rice,Grocery\n")
    assert not result.valid
    assert "Amount_INR" in result.errors[0]


def test_bad_dates_negative_and_blank_values_are_excluded():
    raw = b"Date,Item_Name,Category,Amount_INR\nnot-a-date,Rice,Grocery,10\n2026-09-01,,Grocery,20\n2026-09-02,Milk,Dairy,-5\n2026-09-03,Tea,Beverages,30\n"
    result = validate_and_clean_csv(raw)
    assert result.valid
    assert result.valid_rows == 1
    assert result.invalid_rows == 3


def test_empty_file_is_safe():
    result = validate_and_clean_csv(b"")
    assert not result.valid
    assert result.errors


def test_duplicate_rows_are_removed_with_warning():
    raw = (
        b"Date,Item_Name,Category,Amount_INR\n"
        b"2026-09-01,Rice,Grocery,100\n"
        b"2026-09-01,Rice,Grocery,100\n"
    )
    result = validate_and_clean_csv(raw)
    assert result.valid
    assert result.valid_rows == 1
    assert result.duplicate_rows == 1
    assert result.warnings


def test_rupee_symbol_and_commas_are_parsed():
    raw = 'Date,Item_Name,Category,Amount_INR\n2026-09-01,Rice,Grocery,"₹1,200.50"\n'.encode("utf-8")
    result = validate_and_clean_csv(raw)
    assert result.valid
    assert result.cleaned_data.iloc[0]["Amount_INR"] == 1200.5


def test_header_only_csv_is_rejected():
    result = validate_and_clean_csv(b"Date,Item_Name,Category,Amount_INR\n")
    assert not result.valid
    assert result.errors


def test_oversized_file_is_rejected():
    raw = b"Date,Item_Name,Category,Amount_INR\n2026-09-01,Rice,Grocery,100\n"
    result = validate_and_clean_csv(raw, max_file_bytes=10)
    assert not result.valid
    assert result.errors