"""Factory Boy builds collections in the context of their parent model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import pytest
from factory import base, declarations

from pytest_factoryboy import register

if TYPE_CHECKING:
    Factory = base.Factory[object]
else:
    Factory = base.Factory  # Older factory_boy versions don't support Factory[...].


@dataclass
class Entry:
    name: str


@dataclass
class Batch:
    entries: list[Entry]


@dataclass
class Summary:
    title: str
    details: dict[str, str]


class EntryFactory(Factory):
    class Meta:
        model = Entry

    name = declarations.Sequence(lambda n: f"entry-{n}")


@register
class BatchFactory(Factory):
    class Meta:
        model = Batch

    entries = declarations.List([declarations.SubFactory(EntryFactory), declarations.SubFactory(EntryFactory)])


@register
class SummaryFactory(Factory):
    class Meta:
        model = Summary

    title = "Original"
    details = declarations.Dict({"title": declarations.SelfAttribute("..title")})


def test_list_builds_independent_entries(batch: Batch):
    first, second = batch.entries
    assert isinstance(first, Entry)
    assert isinstance(second, Entry)
    assert first.name != second.name


@pytest.mark.parametrize("batch__entries", [[Entry("custom")]])
def test_list_accepts_attribute_override(batch: Batch):
    assert batch.entries == [Entry("custom")]


@pytest.mark.parametrize("summary__title", ["Updated"])
def test_dict_uses_parent_attribute(summary: Summary):
    assert summary.details == {"title": "Updated"}
