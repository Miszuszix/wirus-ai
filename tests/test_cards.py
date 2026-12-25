"""Talia: czy liczby kart zgadzają się z CLAUDE.md."""

import pytest

from wirus.engine.cards import (
    BLUE, CARD_COUNTS, CARD_NAMES, EPIDEMIC, GLOVE, GREEN, MEDICAL_ERROR, ORGAN,
    RED, THERAPY, THIEF, TRANSPLANT, VACCINE, VIRUS, WILD, YELLOW, build_deck,
    color_of, kind_of, organ_card, vaccine_card, virus_card,
)  # fmt: skip


def test_deck_has_68_cards():
    assert len(build_deck()) == 68
    assert len(CARD_COUNTS) == len(CARD_NAMES) == 20


@pytest.mark.parametrize("color", [RED, GREEN, BLUE, YELLOW])
def test_normal_color_counts(color):
    deck = build_deck()
    assert deck.count(organ_card(color)) == 5
    assert deck.count(virus_card(color)) == 4
    assert deck.count(vaccine_card(color)) == 4


def test_wild_counts():
    deck = build_deck()
    assert deck.count(organ_card(WILD)) == 1
    assert deck.count(virus_card(WILD)) == 1
    assert deck.count(vaccine_card(WILD)) == 4


def test_therapy_counts():
    deck = build_deck()
    assert deck.count(TRANSPLANT) == 3
    assert deck.count(THIEF) == 3
    assert deck.count(EPIDEMIC) == 2
    assert deck.count(GLOVE) == 1
    assert deck.count(MEDICAL_ERROR) == 1


def test_totals_per_kind():
    kinds = [kind_of(card) for card in build_deck()]
    assert kinds.count(ORGAN) == 21
    assert kinds.count(VIRUS) == 17
    assert kinds.count(VACCINE) == 20
    assert kinds.count(THERAPY) == 10


def test_kind_and_color():
    assert (kind_of(virus_card(BLUE)), color_of(virus_card(BLUE))) == (VIRUS, BLUE)
    assert (kind_of(vaccine_card(WILD)), color_of(vaccine_card(WILD))) == (VACCINE, WILD)
    with pytest.raises(ValueError):
        color_of(GLOVE)
