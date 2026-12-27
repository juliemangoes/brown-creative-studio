"""Small template helpers: the colour of a person or client, and the height of a bar."""

import pytest

from apps.design_system.templatetags.ds import TONES, percent_of, tone


def test_a_name_always_gets_the_same_tone():
    names = ["Casa Maya Restaurant", "Luma Skincare", "Vista Realty", "", None]
    assert [tone(n) for n in names] == [tone(n) for n in names]
    assert all(1 <= tone(n) <= TONES for n in names)


@pytest.mark.parametrize(
    ("value", "highest", "height"),
    [(2, 4, 50), (0, 4, 0), (4, 4, 100), (9, 4, 100), (None, 4, 0), (1, 0, 0), ("x", 4, 0)],
)
def test_percent_of_stays_between_0_and_100(value, highest, height):
    assert percent_of(value, highest) == height
