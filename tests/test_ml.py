"""Focused tests for response-model data generation."""

from app.ml.train import FEATURES, TARGET, generate_training_data


def test_synthetic_training_data_has_required_columns_and_binary_target():
    data = generate_training_data(rows=80, seed=7)
    assert set(FEATURES + [TARGET]).issubset(data.columns)
    assert set(data[TARGET].unique()).issubset({0, 1})
    assert len(data) == 80
