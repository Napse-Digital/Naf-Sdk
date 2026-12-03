from collections.abc import Mapping

import pytest
from naf_sdk.skills import Skill, SkillMetadata
from pydantic import BaseModel, ValidationError


class EchoInput(BaseModel):
    value: str


class EchoOutput(BaseModel):
    value: str


class EchoSkill(Skill[EchoInput, EchoOutput]):
    input_schema = EchoInput
    output_schema = EchoOutput

    async def execute(self, context: Mapping[str, object], payload: EchoInput) -> EchoOutput:
        assert context["tenant_id"] == "tenant-a"
        return EchoOutput(value=payload.value)


def test_metadata_is_versioned_immutable_and_strict() -> None:
    metadata = SkillMetadata(
        id="context",
        version="1.2.0",
        name="Context",
        description="Provides execution context.",
        capabilities=("context.read", "context.resolve"),
    )
    assert metadata.id == "context"
    assert metadata.capabilities == ("context.read", "context.resolve")
    with pytest.raises(ValidationError):
        metadata.name = "Changed"
    with pytest.raises(ValidationError):
        SkillMetadata(
            id="Context Skill",
            version="latest",
            name="Context",
            description="Invalid metadata.",
        )
    with pytest.raises(ValidationError):
        SkillMetadata.model_validate(
            {
                "id": "context",
                "version": "1.0.0",
                "name": "Context",
                "description": "Invalid metadata.",
                "undocumented": True,
            }
        )


@pytest.mark.asyncio
async def test_skill_exposes_one_async_execution_contract() -> None:
    skill = EchoSkill(
        SkillMetadata(
            id="echo",
            version="1.0.0",
            name="Echo",
            description="Returns its input.",
        )
    )
    result = await skill.execute({"tenant_id": "tenant-a"}, EchoInput(value="hello"))
    assert result == EchoOutput(value="hello")
