import traceback

import pytest
from naf_sdk.skills import (
    Skill,
    SkillExecutionContext,
    SkillInput,
    SkillMetadata,
    SkillOutput,
    SkillValidationError,
    serialize_skill_payload,
    validate_skill_input,
    validate_skill_output,
)
from pydantic import ValidationError


class EchoInput(SkillInput):
    value: str


class EchoOutput(SkillOutput):
    value: str


class EchoSkill(Skill[EchoInput, EchoOutput]):
    input_schema = EchoInput
    output_schema = EchoOutput

    async def execute(self, context: SkillExecutionContext, payload: EchoInput) -> EchoOutput:
        assert context["tenant_id"] == "tenant-a"
        return EchoOutput(value=payload.value)


class StructuredInput(SkillInput):
    label: str
    payload: dict[str, str]


class InvalidConstructedInput(SkillInput):
    count: int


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
    validated = skill.validate_input({"value": "hello"})
    context = SkillExecutionContext(
        tenant_id="tenant-a",
        workflow_id="workflow-a",
        run_id="run-a",
        step_id="step-a",
    )
    result = await skill.execute(context, validated)
    assert skill.validate_output(result) == EchoOutput(value="hello")


def test_input_schema_rejects_coercion_and_undeclared_fields() -> None:
    with pytest.raises(SkillValidationError) as coercion:
        validate_skill_input(EchoInput, {"value": 123})
    assert coercion.value.direction == "input"
    assert coercion.value.issues[0].location == ("value",)
    assert coercion.value.issues[0].code == "string_type"

    with pytest.raises(SkillValidationError) as extra:
        validate_skill_input(EchoInput, {"value": "ok", "unexpected": "secret"})
    assert extra.value.issues[0].code == "extra_forbidden"
    assert "secret" not in str(extra.value)


def test_validation_error_is_structured_without_rejected_values() -> None:
    secret = "do-not-leak-this-value"
    with pytest.raises(SkillValidationError) as captured:
        validate_skill_input(EchoInput, {"value": secret, "token": secret})

    error = captured.value
    assert error.direction == "input"
    assert error.issues
    assert all(issue.location for issue in error.issues)
    assert secret not in str(error)
    assert secret not in repr(error.issues)
    assert secret not in "".join(traceback.format_exception(error))


def test_constructed_model_instances_are_revalidated() -> None:
    invalid = InvalidConstructedInput.model_construct(count="not-an-integer")
    with pytest.raises(SkillValidationError) as captured:
        validate_skill_input(InvalidConstructedInput, invalid)
    assert captured.value.issues[0].code == "int_type"


def test_output_schema_is_validated_before_publication() -> None:
    with pytest.raises(SkillValidationError) as captured:
        validate_skill_output(EchoOutput, {"value": 7})
    assert captured.value.direction == "output"
    assert captured.value.issues[0].location == ("value",)


def test_canonical_serialization_is_stable_and_unicode_safe() -> None:
    first = validate_skill_input(
        StructuredInput,
        {"label": "ação", "payload": {"z": "último", "a": "primeiro"}},
    )
    second = validate_skill_input(
        StructuredInput,
        {"payload": {"a": "primeiro", "z": "último"}, "label": "ação"},
    )
    expected = '{"label":"ação","payload":{"a":"primeiro","z":"último"}}'
    assert serialize_skill_payload(first) == expected
    assert serialize_skill_payload(first) == serialize_skill_payload(second)


def test_skill_input_and_output_are_immutable_and_reject_extra_fields() -> None:
    payload = EchoInput(value="hello")
    with pytest.raises(ValidationError):
        payload.value = "changed"
    with pytest.raises(SkillValidationError):
        validate_skill_input(EchoInput, {"value": "hello", "extra": True})
    with pytest.raises(SkillValidationError):
        validate_skill_output(EchoOutput, {"value": "hello", "extra": True})


def test_skill_rejects_schemas_that_skip_the_explicit_bases() -> None:
    with pytest.raises(TypeError, match="input_schema inheriting from SkillInput"):
        type("InvalidSkill", (Skill,), {"input_schema": object})


def test_skill_requires_both_explicit_schema_base_classes() -> None:
    with pytest.raises(TypeError, match="output_schema inheriting from SkillOutput"):
        type("MissingOutputSkill", (Skill,), {"input_schema": EchoInput})

    with pytest.raises(TypeError, match="output_schema inheriting from SkillOutput"):
        type(
            "InvalidOutputSkill",
            (Skill,),
            {"input_schema": EchoInput, "output_schema": object},
        )
