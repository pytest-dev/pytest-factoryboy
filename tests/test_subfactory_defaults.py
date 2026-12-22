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


def test_subfactory_shares_registered_fixture(bar: Bar, bar_factory, foo: Foo) -> None:
    """Inline defaults cannot change the already-created fixture."""
    assert bar.b is bar_factory().b is bar_factory.create().b is foo
    assert foo.c == "default"


def test_only_the_child_is_shared(bar_factory) -> None:
    first, second = bar_factory(), bar_factory()
    assert first is not second
    assert first.b is second.b


def test_non_create_strategies_leave_subfactory_to_factory_boy(bar_factory, request) -> None:
    assert bar_factory.build(a="built").b.c == "built"
    assert bar_factory.stub(a="stubbed").b.c == "stubbed"
    assert "foo" not in request.fixturenames


def test_call_overrides_win(bar_factory, foo: Foo) -> None:
    other = Foo("other")
    assert bar_factory(b=other).b is other
    assert bar_factory(b__c="nested").b.c == "nested"
    assert bar_factory().b is foo
    assert BarFactory().b is not foo


@pytest.mark.parametrize("foo__c", ["custom"])
def test_target_parametrization(bar_factory) -> None:
    assert bar_factory().b.c == "custom"


@pytest.mark.parametrize("bar__b", [LazyFixture(lambda: Foo("override"))])
def test_model_fixture_subfactory_override_still_works(bar: Bar, foo: Foo) -> None:
    """Explicitly overriding the attribute fixture still replaces the SubFactory."""
    assert bar.b is not foo
    assert bar.b.c == "override"


class UnregisteredFooFactory(FooFactory):
    c = "unregistered"


@register(_name="other_bar")
class OtherBarFactory(BarFactory):
    b = factory.SubFactory(UnregisteredFooFactory)


def test_unregistered_factory_with_same_model(other_bar_factory, foo: Foo) -> None:
    child = other_bar_factory().b
    assert child is not foo
    assert child.c == "unregistered"
