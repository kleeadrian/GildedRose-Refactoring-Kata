# -*- coding: utf-8 -*-
import pytest

from gilded_rose import GildedRose, Item

AGED_BRIE = "Aged Brie"
BACKSTAGE_PASS = "Backstage passes to a TAFKAL80ETC concert"
SULFURAS = "Sulfuras, Hand of Ragnaros"
CONJURED = "Conjured Mana Cake"
NORMAL = "+5 Dexterity Vest"


def update_once(name, sell_in, quality):
    item = Item(name, sell_in, quality)
    GildedRose([item]).update_quality()
    return item.sell_in, item.quality


# Normal items

def test_normal_item_decreases_sell_in_and_quality_by_one():
    assert update_once(NORMAL, 5, 10) == (4, 9)


@pytest.mark.parametrize(
    "sell_in, quality, expected",
    [
        (0, 10, (-1, 8)),
        (-1, 10, (-2, 8)),
    ],
    ids=["on_sell_date", "after_sell_date"],
)
def test_normal_item_degrades_twice_as_fast_once_sell_date_passed(sell_in, quality, expected):
    assert update_once(NORMAL, sell_in, quality) == expected


@pytest.mark.parametrize(
    "sell_in, quality, expected",
    [
        (5, 0, (4, 0)),
        (0, 1, (-1, 0)),
        (0, 0, (-1, 0)),
    ],
    ids=["zero_before_sell_date", "one_after_sell_date", "zero_after_sell_date"],
)
def test_normal_item_quality_is_never_negative(sell_in, quality, expected):
    assert update_once(NORMAL, sell_in, quality) == expected


# Aged Brie

def test_aged_brie_increases_in_quality_as_it_ages():
    assert update_once(AGED_BRIE, 5, 10) == (4, 11)


def test_aged_brie_increases_by_two_after_sell_date_current_behavior():
    # Not stated in the requirements; locks in the legacy implementation's behavior.
    assert update_once(AGED_BRIE, 0, 10) == (-1, 12)


@pytest.mark.parametrize(
    "sell_in, quality, expected",
    [
        (5, 50, (4, 50)),
        (0, 49, (-1, 50)),
        (-1, 49, (-2, 50)),
    ],
    ids=["already_at_cap", "double_increase_capped", "after_sell_date_capped"],
)
def test_aged_brie_quality_never_exceeds_50(sell_in, quality, expected):
    assert update_once(AGED_BRIE, sell_in, quality) == expected


# Backstage passes

@pytest.mark.parametrize(
    "sell_in, expected",
    [
        (11, (10, 21)),
        (10, (9, 22)),
        (6, (5, 22)),
        (5, (4, 23)),
        (1, (0, 23)),
    ],
    ids=["11_days_plus_1", "10_days_plus_2", "6_days_plus_2", "5_days_plus_3", "1_day_plus_3"],
)
def test_backstage_pass_quality_increase_depends_on_days_left(sell_in, expected):
    assert update_once(BACKSTAGE_PASS, sell_in, 20) == expected


@pytest.mark.parametrize(
    "sell_in, expected",
    [
        (0, (-1, 0)),
        (-1, (-2, 0)),
    ],
    ids=["on_concert_day", "after_concert"],
)
def test_backstage_pass_quality_drops_to_zero_after_concert(sell_in, expected):
    assert update_once(BACKSTAGE_PASS, sell_in, 20) == expected


@pytest.mark.parametrize(
    "sell_in, quality",
    [
        (10, 49),
        (5, 48),
        (5, 49),
        (5, 50),
    ],
    ids=["plus_2_from_49", "plus_3_from_48", "plus_3_from_49", "already_at_cap"],
)
def test_backstage_pass_quality_never_exceeds_50(sell_in, quality):
    assert update_once(BACKSTAGE_PASS, sell_in, quality) == (sell_in - 1, 50)


def test_backstage_pass_quality_over_many_days_crosses_every_boundary():
    item = Item(BACKSTAGE_PASS, 11, 20)
    gilded_rose = GildedRose([item])

    qualities = []
    for _ in range(12):
        gilded_rose.update_quality()
        qualities.append(item.quality)

    assert qualities == [21, 23, 25, 27, 29, 31, 34, 37, 40, 43, 46, 0]
    assert item.sell_in == -1


# Sulfuras

@pytest.mark.parametrize(
    "sell_in",
    [0, -1, 5],
    ids=["on_sell_date", "after_sell_date", "before_sell_date"],
)
def test_sulfuras_never_changes_sell_in_or_quality(sell_in):
    assert update_once(SULFURAS, sell_in, 80) == (sell_in, 80)


# Conjured

@pytest.mark.xfail(strict=True, reason="Conjured items not implemented yet")
@pytest.mark.parametrize(
    "sell_in, quality, expected",
    [
        (3, 6, (2, 4)),
        (0, 6, (-1, 2)),
        (0, 3, (-1, 0)),
    ],
    ids=["before_sell_date_minus_2", "after_sell_date_minus_4", "never_negative_after_sell_date"],
)
def test_conjured_item_degrades_twice_as_fast_as_normal(sell_in, quality, expected):
    assert update_once(CONJURED, sell_in, quality) == expected


# Collection behavior

def test_each_item_in_inventory_is_updated_independently():
    items = [
        Item(NORMAL, 10, 20),
        Item(AGED_BRIE, 2, 0),
        Item(SULFURAS, 0, 80),
        Item(BACKSTAGE_PASS, 5, 49),
    ]

    GildedRose(items).update_quality()

    assert [(i.name, i.sell_in, i.quality) for i in items] == [
        (NORMAL, 9, 19),
        (AGED_BRIE, 1, 1),
        (SULFURAS, 0, 80),
        (BACKSTAGE_PASS, 4, 50),
    ]


def test_update_quality_with_empty_inventory_does_nothing():
    items = []

    GildedRose(items).update_quality()

    assert items == []


# Item

def test_item_repr_lists_name_sell_in_and_quality():
    assert repr(Item("foo", 1, 2)) == "foo, 1, 2"
