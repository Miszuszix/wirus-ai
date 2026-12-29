"""Sprawdza tylko, czy pakiet jest zainstalowany i da się go zaimportować."""

import importlib

import pytest


@pytest.mark.parametrize("name", ["engine", "bots", "rl", "cli", "web"])
def test_package_can_be_imported(name):
    importlib.import_module(f"wirus.{name}")
