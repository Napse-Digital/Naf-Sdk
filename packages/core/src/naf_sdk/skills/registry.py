"""Injectable, runtime-scoped registry for NAF SDK skills."""

from __future__ import annotations

from threading import RLock
from typing import Any

from naf_sdk.skills.contracts import Skill


class SkillRegistryError(LookupError):
    """Base error for registry lookup and registration failures."""


class SkillAlreadyRegisteredError(SkillRegistryError):
    """Raised when a skill id and exact version are already registered."""

    def __init__(self, skill_id: str, version: str) -> None:
        self.skill_id = skill_id
        self.version = version
        super().__init__(f"Skill {skill_id!r} version {version!r} is already registered.")


class SkillNotFoundError(SkillRegistryError):
    """Raised when no version of the requested skill id is registered."""

    def __init__(self, skill_id: str) -> None:
        self.skill_id = skill_id
        super().__init__(f"Skill {skill_id!r} is not registered.")


class SkillVersionNotFoundError(SkillRegistryError):
    """Raised when an exact requested version is not registered."""

    def __init__(
        self,
        skill_id: str,
        requested_version: str,
        available_versions: tuple[str, ...],
    ) -> None:
        self.skill_id = skill_id
        self.requested_version = requested_version
        self.available_versions = available_versions
        super().__init__(
            f"Skill {skill_id!r} version {requested_version!r} is not registered; "
            f"available versions: {available_versions!r}."
        )


class AmbiguousSkillVersionError(SkillRegistryError):
    """Raised when an id has multiple versions and no version was requested."""

    def __init__(self, skill_id: str, available_versions: tuple[str, ...]) -> None:
        self.skill_id = skill_id
        self.available_versions = available_versions
        super().__init__(
            f"Skill {skill_id!r} has multiple registered versions; "
            f"request one explicitly: {available_versions!r}."
        )


class SkillRegistry:
    """Mutable registry owned and injected by one runtime instance.

    Resolution is exact by default: omitting a version is accepted only when
    exactly one version is registered. The registry never performs implicit
    latest-version selection, compatibility fallback, or cross-instance lookup.
    Capability discovery returns every matching candidate in stable id/version
    order so the caller can make an explicit selection.
    """

    def __init__(self) -> None:
        self._skills: dict[tuple[str, str], Skill[Any, Any]] = {}
        self._lock = RLock()

    def register(self, skill: Skill[Any, Any]) -> None:
        """Register one skill; duplicate id+version pairs are rejected."""

        key = (skill.metadata.id, skill.metadata.version)
        with self._lock:
            if key in self._skills:
                raise SkillAlreadyRegisteredError(*key)
            self._skills[key] = skill

    def resolve(self, skill_id: str, version: str | None = None) -> Skill[Any, Any]:
        """Resolve an exact version or the sole registered version for an id."""

        with self._lock:
            available_versions = tuple(
                sorted(
                    registered_version
                    for registered_id, registered_version in self._skills
                    if registered_id == skill_id
                )
            )
            if not available_versions:
                raise SkillNotFoundError(skill_id)
            if version is None:
                if len(available_versions) > 1:
                    raise AmbiguousSkillVersionError(skill_id, available_versions)
                version = available_versions[0]
            skill = self._skills.get((skill_id, version))
            if skill is None:
                raise SkillVersionNotFoundError(skill_id, version, available_versions)
            return skill

    def versions(self, skill_id: str) -> tuple[str, ...]:
        """Return registered version strings in deterministic lexical order."""

        with self._lock:
            versions = tuple(
                sorted(
                    version
                    for registered_id, version in self._skills
                    if registered_id == skill_id
                )
            )
        if not versions:
            raise SkillNotFoundError(skill_id)
        return versions

    def find_by_capability(
        self,
        capability: str,
        *,
        version: str | None = None,
    ) -> tuple[Skill[Any, Any], ...]:
        """Return every registered skill declaring a capability.

        When supplied, version is an exact version filter, not a range or
        compatibility constraint. Empty results are returned as an empty tuple.
        """

        normalized_capability = capability.strip()
        if not normalized_capability:
            raise ValueError("Capability must be a non-empty string.")
        with self._lock:
            matches = tuple(
                skill
                for (skill_id, registered_version), skill in sorted(self._skills.items())
                if normalized_capability in skill.metadata.capabilities
                and (version is None or registered_version == version)
            )
        return matches

    def list_skills(self) -> tuple[Skill[Any, Any], ...]:
        """Return all registered skills in stable id/version order."""

        with self._lock:
            return tuple(self._skills[key] for key in sorted(self._skills))
