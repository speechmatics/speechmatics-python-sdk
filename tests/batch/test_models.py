import pytest

from speechmatics.batch._models import EntitiesConfig
from speechmatics.batch._models import JobConfig
from speechmatics.batch._models import JobType
from speechmatics.batch._models import Model
from speechmatics.batch._models import OperatingPoint
from speechmatics.batch._models import RecognitionResult
from speechmatics.batch._models import RedactionConfig
from speechmatics.batch._models import RedactionEntityClass
from speechmatics.batch._models import TranscriptFilteringConfig
from speechmatics.batch._models import TranscriptionConfig


class TestTranscriptFilteringConfigToDict:
    def test_remove_disfluencies_true_serializes_correctly(self):
        config = TranscriptionConfig(transcript_filtering_config=TranscriptFilteringConfig(remove_disfluencies=True))
        result = config.to_dict()
        assert result["transcript_filtering_config"] == {"remove_disfluencies": True}

    def test_remove_disfluencies_false_included_in_output(self):
        config = TranscriptionConfig(transcript_filtering_config=TranscriptFilteringConfig(remove_disfluencies=False))
        result = config.to_dict()
        assert result["transcript_filtering_config"] == {"remove_disfluencies": False}

    def test_none_excluded_from_output(self):
        config = TranscriptionConfig()
        result = config.to_dict()
        assert "transcript_filtering_config" not in result

    def test_remove_disfluencies_omitted_when_unset(self):
        config = TranscriptionConfig(transcript_filtering_config=TranscriptFilteringConfig())
        result = config.to_dict()
        assert result["transcript_filtering_config"] == {}

    def test_replacements_serialized(self):
        replacements = [{"from": "um", "to": ""}, {"from": "uh", "to": ""}]
        config = TranscriptionConfig(transcript_filtering_config=TranscriptFilteringConfig(replacements=replacements))
        result = config.to_dict()
        assert result["transcript_filtering_config"] == {
            "replacements": replacements,
        }

    def test_replacements_absent_when_none(self):
        config = TranscriptionConfig(transcript_filtering_config=TranscriptFilteringConfig(remove_disfluencies=True))
        result = config.to_dict()
        assert "replacements" not in result["transcript_filtering_config"]

    def test_replacements_and_remove_disfluencies_together(self):
        replacements = [{"from": "gonna", "to": "going to"}]
        config = TranscriptionConfig(
            transcript_filtering_config=TranscriptFilteringConfig(remove_disfluencies=True, replacements=replacements)
        )
        result = config.to_dict()
        assert result["transcript_filtering_config"] == {
            "remove_disfluencies": True,
            "replacements": replacements,
        }


class TestTranscriptFilteringConfigFromDict:
    def test_dict_form_deserializes_to_config_object(self):
        data = {
            "type": "transcription",
            "transcription_config": {
                "language": "en",
                "transcript_filtering_config": {"remove_disfluencies": True},
            },
        }
        job_config = JobConfig.from_dict(data)
        assert job_config.transcription_config is not None
        tfc = job_config.transcription_config.transcript_filtering_config
        assert isinstance(tfc, TranscriptFilteringConfig)
        assert tfc.remove_disfluencies is True

    def test_absent_field_is_none(self):
        data = {
            "type": "transcription",
            "transcription_config": {"language": "en"},
        }
        job_config = JobConfig.from_dict(data)
        assert job_config.transcription_config is not None
        assert job_config.transcription_config.transcript_filtering_config is None

    def test_dict_with_replacements_deserializes(self):
        replacements = [{"from": "um", "to": ""}, {"from": "uh", "to": ""}]
        data = {
            "type": "transcription",
            "transcription_config": {
                "language": "en",
                "transcript_filtering_config": {"replacements": replacements},
            },
        }
        job_config = JobConfig.from_dict(data)
        assert job_config.transcription_config is not None
        tfc = job_config.transcription_config.transcript_filtering_config
        assert isinstance(tfc, TranscriptFilteringConfig)
        assert tfc.replacements == replacements

    def test_dict_with_replacements_and_remove_disfluencies_deserializes(self):
        replacements = [{"from": "gonna", "to": "going to"}]
        data = {
            "type": "transcription",
            "transcription_config": {
                "language": "en",
                "transcript_filtering_config": {
                    "remove_disfluencies": True,
                    "replacements": replacements,
                },
            },
        }
        job_config = JobConfig.from_dict(data)
        assert job_config.transcription_config is not None
        tfc = job_config.transcription_config.transcript_filtering_config
        assert isinstance(tfc, TranscriptFilteringConfig)
        assert tfc.remove_disfluencies is True
        assert tfc.replacements == replacements


class TestOutputConfigFromDict:
    def test_output_config_deserialized(self):
        data = {
            "type": "transcription",
            "output_config": {"generate_lattice": True},
        }
        job_config = JobConfig.from_dict(data)
        assert job_config.output_config is not None
        assert job_config.output_config.generate_lattice is True

    def test_absent_output_config_is_none(self):
        data = {"type": "transcription"}
        job_config = JobConfig.from_dict(data)
        assert job_config.output_config is None


class TestModelToDict:
    def test_model_gets_serialized(self):
        config = TranscriptionConfig(model=Model.MELIA_1)
        result = config.to_dict()
        assert result["model"] == Model.MELIA_1
        assert "operating_point" not in result

    def test_oak_model_gets_serialized(self):
        config = TranscriptionConfig(model=Model.OAK_1)
        result = config.to_dict()
        assert result["model"] == Model.OAK_1
        assert "operating_point" not in result

    def test_operating_point_gets_serialized(self):
        config = TranscriptionConfig(operating_point=OperatingPoint.STANDARD)
        result = config.to_dict()
        assert result["operating_point"] == OperatingPoint.STANDARD
        assert "model" not in result

    def test_default_model_is_enhanced(self):
        config = TranscriptionConfig()
        result = config.to_dict()
        assert result["model"] == Model.ENHANCED
        assert "operating_point" not in result

    def test_model_and_operating_point_raises(self):
        with pytest.raises(ValueError):
            TranscriptionConfig(model=Model.STANDARD, operating_point=OperatingPoint.STANDARD)


class TestLanguageHintsToDict:
    def test_language_hints_serializes_correctly(self):
        config = TranscriptionConfig(language_hints=["en", "fr"])
        result = config.to_dict()
        assert result["language_hints"] == ["en", "fr"]
        assert "language_hints_strict" not in result

    def test_language_hints_strict_true_serializes_correctly(self):
        config = TranscriptionConfig(language_hints=["en"], language_hints_strict=True)
        result = config.to_dict()
        assert result["language_hints"] == ["en"]
        assert result["language_hints_strict"] is True

    def test_language_hints_strict_false_serializes_correctly(self):
        config = TranscriptionConfig(language_hints=["en"], language_hints_strict=False)
        result = config.to_dict()
        assert result["language_hints"] == ["en"]
        assert "language_hints_strict" in result
        assert result["language_hints_strict"] is False

    def test_language_hints_absent_when_none(self):
        config = TranscriptionConfig()
        result = config.to_dict()
        assert "language_hints" not in result
        assert "language_hints_strict" not in result


class TestLanguageHintsFromDict:
    def test_language_hints_deserializes_correctly(self):
        data = {
            "type": "transcription",
            "transcription_config": {
                "language": "en",
                "language_hints": ["en", "fr"],
            },
        }
        job_config = JobConfig.from_dict(data)
        assert job_config.transcription_config is not None
        assert job_config.transcription_config.language_hints == ["en", "fr"]

    def test_language_hints_strict_deserializes_correctly(self):
        data = {
            "type": "transcription",
            "transcription_config": {
                "language": "en",
                "language_hints": ["en"],
                "language_hints_strict": True,
            },
        }
        job_config = JobConfig.from_dict(data)
        assert job_config.transcription_config is not None
        assert job_config.transcription_config.language_hints_strict is True

    def test_absent_fields_are_none(self):
        data = {
            "type": "transcription",
            "transcription_config": {"language": "en"},
        }
        job_config = JobConfig.from_dict(data)
        assert job_config.transcription_config
        assert job_config.transcription_config.language_hints is None
        assert job_config.transcription_config.language_hints_strict is None


class TestEntityDetectionAndRedactionToDict:
    def test_entities_config_serializes_correctly(self):
        config = TranscriptionConfig(
            enable_entities=True,
            entities_config=EntitiesConfig(detect_advanced_entities=True),
        )
        result = config.to_dict()
        assert result["enable_entities"] is True
        assert result["entities_config"] == {"detect_advanced_entities": True}

    def test_empty_entities_config_serializes_to_empty_dict(self):
        result = TranscriptionConfig(entities_config=EntitiesConfig()).to_dict()
        assert result["entities_config"] == {}

    def test_redaction_with_enum_values_serializes_to_strings(self):
        config = TranscriptionConfig(
            enable_redaction=True,
            redaction_config=RedactionConfig(
                entity_classes=[RedactionEntityClass.PII, RedactionEntityClass.CREDIT_CARD]
            ),
        )
        result = config.to_dict()
        assert result["enable_redaction"] is True
        assert result["redaction_config"] == {"entity_classes": ["pii", "credit_card"]}
        assert all(type(ec) is str for ec in result["redaction_config"]["entity_classes"])

    def test_redaction_accepts_plain_strings_and_mixed_values(self):
        config = TranscriptionConfig(
            enable_redaction=True,
            redaction_config=RedactionConfig(entity_classes=[RedactionEntityClass.DOB, "some_future_class"]),
        )
        assert config.to_dict()["redaction_config"] == {"entity_classes": ["dob", "some_future_class"]}

    def test_fields_absent_when_unset(self):
        result = TranscriptionConfig().to_dict()
        assert "entities_config" not in result
        assert "enable_redaction" not in result
        assert "redaction_config" not in result

    def test_job_config_to_dict_includes_nested_configs(self):
        job_config = JobConfig(
            type=JobType.TRANSCRIPTION,
            transcription_config=TranscriptionConfig(
                enable_entities=True,
                entities_config=EntitiesConfig(detect_advanced_entities=True),
                enable_redaction=True,
                redaction_config=RedactionConfig(entity_classes=[RedactionEntityClass.GDPR]),
            ),
        )
        tc = job_config.to_dict()["transcription_config"]
        assert tc["entities_config"] == {"detect_advanced_entities": True}
        assert tc["redaction_config"] == {"entity_classes": ["gdpr"]}


class TestEntityDetectionAndRedactionFromDict:
    def test_dict_form_deserializes_to_config_objects(self):
        data = {
            "type": "transcription",
            "transcription_config": {
                "language": "en",
                "enable_entities": True,
                "entities_config": {"detect_advanced_entities": True},
                "enable_redaction": True,
                "redaction_config": {"entity_classes": ["pii", "credit_card"]},
            },
        }
        tc = JobConfig.from_dict(data).transcription_config
        assert tc is not None
        assert isinstance(tc.entities_config, EntitiesConfig)
        assert tc.entities_config.detect_advanced_entities is True
        assert tc.enable_redaction is True
        assert isinstance(tc.redaction_config, RedactionConfig)
        assert tc.redaction_config.entity_classes == ["pii", "credit_card"]

    def test_round_trip(self):
        original = JobConfig(
            type=JobType.TRANSCRIPTION,
            transcription_config=TranscriptionConfig(
                enable_entities=True,
                entities_config=EntitiesConfig(detect_advanced_entities=True),
                enable_redaction=True,
                redaction_config=RedactionConfig(entity_classes=[RedactionEntityClass.HIPAA_SAFE_HARBOR, "name"]),
            ),
        )
        assert JobConfig.from_dict(original.to_dict()).to_dict() == original.to_dict()

    def test_absent_fields_are_none(self):
        tc = JobConfig.from_dict(
            {"type": "transcription", "transcription_config": {"language": "en"}}
        ).transcription_config
        assert tc is not None
        assert tc.entities_config is None
        assert tc.enable_redaction is None
        assert tc.redaction_config is None


class TestRedactionEntityClass:
    def test_values_are_strings(self):
        assert RedactionEntityClass.NAME_GIVEN == "name_given"
        assert RedactionEntityClass("quebec_privacy_act") is RedactionEntityClass.QUEBEC_PRIVACY_ACT

    def test_exported_from_package(self):
        import speechmatics.batch as batch

        assert batch.EntitiesConfig is EntitiesConfig
        assert batch.RedactionConfig is RedactionConfig
        assert batch.RedactionEntityClass is RedactionEntityClass


class TestRecognitionResultEntityClass:
    def test_entity_class_parsed(self):
        result = RecognitionResult.from_dict(
            {
                "type": "entity",
                "start_time": 1.0,
                "end_time": 1.5,
                "entity_class": "name_given",
                "alternatives": [{"content": "[name_given]", "confidence": 1.0, "language": "en"}],
            }
        )
        assert result.entity_class == "name_given"

    def test_entity_class_absent_is_none(self):
        result = RecognitionResult.from_dict({"type": "word", "start_time": 0.0, "end_time": 0.5})
        assert result.entity_class is None
