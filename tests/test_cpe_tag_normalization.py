"""Canonical CPE identity normalization shared with Plum-Island ingestion."""

import pytest
from plum_antibodies import validate_tag, validate_tags


@pytest.mark.parametrize("part", ["a", "h", "o"])
def test_cpe_aliases_normalize_and_deduplicate(part):
    """Imports and document normalization converge on one URI-style identity."""
    canonical = f"cpe:/{part}:vendor:product"
    assert validate_tag(f"TAG:CPE:{part.upper()}:VENDOR:PRODUCT") == canonical
    assert validate_tags([canonical, f"cpe:{part}:vendor:product"]) == [canonical]


@pytest.mark.parametrize("tag", ["product:cpe:a:v:p", "cpe:2.3:a:v:p", "cpe:cisco:ios"])
def test_unrelated_tag_forms_are_preserved(tag):
    """Only the explicit application, hardware and OS aliases are converted."""
    assert validate_tag(tag) == tag
