"""Stany organów i zasady dopasowania kolorów (tabele z CLAUDE.md)."""

import pytest

from wirus.engine.body import (
    IMMUNE, INFECTED, STERILE, VACCINATED, can_place_vaccine, can_place_virus,
    empty_body, has_won, healthy_count, organ_state,
)  # fmt: skip
from wirus.engine.cards import BLUE, GREEN, RED, WILD, YELLOW, vaccine_card, virus_card

ALL_COLORS = {RED, GREEN, BLUE, YELLOW, WILD}


def allowed_colors(check, make_card, organ_color, lying):
    """Zbiór kolorów kart, które wolno położyć na dany organ."""
    return {c for c in ALL_COLORS if check(make_card(c), organ_color, lying)}


def viruses_on(organ_color, lying):
    return allowed_colors(can_place_virus, virus_card, organ_color, lying)


def vaccines_on(organ_color, lying):
    return allowed_colors(can_place_vaccine, vaccine_card, organ_color, lying)


def test_organ_states():
    assert organ_state(()) == STERILE
    assert organ_state((virus_card(RED),)) == INFECTED
    assert organ_state((vaccine_card(RED),)) == VACCINATED
    assert organ_state((vaccine_card(RED), vaccine_card(WILD))) == IMMUNE


# Tabela "zwykły czerwony organ, na którym leży już jedna karta" z CLAUDE.md.
@pytest.mark.parametrize(
    "lying, viruses, vaccines",
    [
        ((), {RED, WILD}, {RED, WILD}),
        ((virus_card(RED),), {RED, WILD}, {RED, WILD}),
        ((virus_card(WILD),), {RED, WILD}, ALL_COLORS),
        ((vaccine_card(RED),), {RED, WILD}, {RED, WILD}),
        ((vaccine_card(WILD),), ALL_COLORS, {RED, WILD}),
        ((vaccine_card(RED), vaccine_card(RED)), set(), set()),
        ((vaccine_card(RED), vaccine_card(WILD)), set(), set()),
    ],
)
def test_red_organ_table(lying, viruses, vaccines):
    assert viruses_on(RED, lying) == viruses
    assert vaccines_on(RED, lying) == vaccines


@pytest.mark.parametrize(
    "lying",
    [(), (virus_card(BLUE),), (virus_card(WILD),), (vaccine_card(BLUE),), (vaccine_card(WILD),)],
)
def test_wild_organ_accepts_every_color(lying):
    assert viruses_on(WILD, lying) == ALL_COLORS
    assert vaccines_on(WILD, lying) == ALL_COLORS


def test_immune_wild_organ_accepts_nothing():
    lying = (vaccine_card(BLUE), vaccine_card(BLUE))
    assert viruses_on(WILD, lying) == set()
    assert vaccines_on(WILD, lying) == set()


def test_healthy_count_and_win():
    body = empty_body()
    assert healthy_count(body) == 0
    body[RED] = ()
    body[GREEN] = (vaccine_card(GREEN),)
    body[BLUE] = (vaccine_card(BLUE), vaccine_card(WILD))
    body[YELLOW] = (virus_card(YELLOW),)
    assert healthy_count(body) == 3
    assert not has_won(body)
    body[WILD] = ()  # wielokolorowy liczy się jako czwarty zdrowy
    assert has_won(body)
