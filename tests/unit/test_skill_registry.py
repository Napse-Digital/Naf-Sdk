from collections.abc import Mapping
from importlib import import_module

import pytest
from naf_sdk.skills import (
    AmbiguousSkillVersionError,
    Skill,
    SkillAlreadyRegisteredError,
    SkillInput,
    SkillMetadata,
    SkillNotFoundError,
    SkillOutput,
    SkillRegistry,
    SkillVersionNotFoundError,
)


class RegistryInput(SkillInput):
    query: str


class RegistryOutput(SkillOutput):
    result: str


class RegistryTestSkill(Skill[RegistryInput, RegistryOutput]):
    input_schema = RegistryInput
    output_schema = RegistryOutput

    async def execute(
        self,
        context: Mapping[str, object],
        payload: RegistryInput,
    ) -> RegistryOutput:
        return RegistryOutput(result=payload.query)


def make_skill(
    version: str = "1.0.0",
    *,
    capabilities: tuple[str, ...] = ("search.read",),
) -> RegistryTestSkill:
    return RegistryTestSkill(
        SkillMetadata(
            id="search",
            version=version,
            name="Search",
            description="Searches registered sources.",
            capabilities=capabilities,
        )
    )


def test_registries_are_isolated_per_runtime_instance() -> None:
    first = SkillRegistry()
    second = SkillRegistry()
    skill = make_skill()

    first.register(skill)

    assert first.resolve("search", "1.0.0") is skill
    assert first.resolve("search") is skill
    assert first.list_skills() == (skill,)
    assert second.list_skills() == ()
    with pytest.raises(SkillNotFoundError):
        second.resolve("search")


def test_duplicate_id_and_exact_version_are_rejected() -> None:
    registry = SkillRegistry()
    registry.register(make_skill())

    with pytest.raises(SkillAlreadyRegisteredError) as captured:
        registry.register(make_skill())

    assert captured.value.skill_id == "search"
    assert captured.value.version == "1.0.0"


def test_distinct_versions_require_explicit_selection_when_ambiguous() -> None:
    registry = SkillRegistry()
    stable = make_skill("1.0.0")
    next_version = make_skill("2.0.0")
    registry.register(stable)
    registry.register(next_version)

    assert registry.versions("search") == ("1.0.0", "2.0.0")
    assert registry.resolve("search", "1.0.0") is stable
    assert registry.resolve("search", "2.0.0") is next_version
    with pytest.raises(AmbiguousSkillVersionError) as captured:
        registry.resolve("search")
    assert captured.value.available_versions == ("1.0.0", "2.0.0")


def test_missing_skill_and_incompatible_version_raise_typed_errors() -> None:
    registry = SkillRegistry()
    registry.register(make_skill())

    with pytest.raises(SkillNotFoundError) as missing:
        registry.resolve("memory")
    assert missing.value.skill_id == "memory"

    with pytest.raises(SkillVersionNotFoundError) as incompatible:
        registry.resolve("search", "3.0.0")
    assert incompatible.value.requested_version == "3.0.0"
    assert incompatible.value.available_versions == ("1.0.0",)


def test_capability_discovery_returns_all_candidates_in_stable_order() -> None:
    registry = SkillRegistry()
    v2 = make_skill("2.0.0", capabilities=("search.read", "search.rank"))
    v1 = make_skill("1.0.0", capabilities=("search.read",))
    other = RegistryTestSkill(
        SkillMetadata(
            id="context",
            version="1.0.0",
            name="Context",
            description="Builds context.",
            capabilities=("context.read",),
        )
    )
    registry.register(v2)
    registry.register(other)
    registry.register(v1)

    assert registry.find_by_capability("search.read") == (v1, v2)
    assert registry.find_by_capability("search.read", version="2.0.0") == (v2,)
    assert registry.find_by_capability("search.rank") == (v2,)
    assert registry.find_by_capability("unknown.capability") == ()


def test_capability_query_rejects_empty_names() -> None:
    with pytest.raises(ValueError, match="non-empty"):
        SkillRegistry().find_by_capability("  ")


def test_registry_has_no_process_global_instance() -> None:
    registry_module = import_module("naf_sdk.skills.registry")
    assert not hasattr(registry_module, "skill_registry")
