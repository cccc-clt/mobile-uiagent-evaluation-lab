from scripts.validate_data import validate_all


def test_validate_data_accepts_current_dataset():
    errors = validate_all()

    assert errors == []
