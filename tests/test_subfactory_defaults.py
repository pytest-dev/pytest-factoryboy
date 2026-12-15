"""Tests for SubFactory declarations with inline defaults."""

from __future__ import annotations

import factory
import pytest

from pytest_factoryboy import LazyFixture, register


class Foo:
    """Sub-factory model."""

    def __init__(self, c: str) -> None:
        self.c = c


class Bar:
    """Parent model."""

    def __init__(self, a: str, b: Foo) -> None:
        self.a = a
        self.b = b


class FooFactory(factory.Factory):
    """Foo factory."""

    class Meta:
        model = Foo

    c = "default"


class BarFactory(factory.Factory):
    """Bar factory with a SelfAttribute in a SubFactory default."""

    class Meta:
        model = Bar

    a = "parent value"
    b = factory.SubFactory(FooFactory, c=factory.SelfAttribute("..a"))


register(FooFactory)
register(BarFactory)


def test_model_fixture_respects_subfactory_defaults(bar: Bar) -> None:
    """The model fixture evaluates SubFactory inline defaults like the factory fixture."""
    assert bar.b.c == bar.a


@pytest.mark.parametrize("bar__b", [LazyFixture(lambda foo: foo)])
def test_model_fixture_subfactory_override_still_works(bar: Bar, foo: Foo) -> None:
    """Explicitly overriding the attribute fixture still replaces the SubFactory."""
    assert bar.b is foo
