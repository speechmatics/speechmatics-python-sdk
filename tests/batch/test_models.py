import pytest

from speechmatics.batch._models import JobConfig
from speechmatics.batch._models import Model
from speechmatics.batch._models import OperatingPoint
from speechmatics.batch._models import TranscriptFilteringConfig
from speechmatics.batch._models import TranscriptionConfig


class TestTranscriptFilteringConfigToDict:
    def test_remove_disfluencies_true_serializes_correctly(self):
        config = TranscriptionConfig(
            transcript_filtering_config=TranscriptFilteringConfig(remove_disfluencies=True)
        )
        result = config.to_dict()
        assert result["transcript_filtering_config"] == {"remove_disfluencies": True}

    def test_remove_disfluencies_false_included_in_output(self):
        config = TranscriptionConfig(
            transcript_filtering_config=TranscriptFilteringConfig(remove_disfluencies=False)
        )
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
        config = TranscriptionConfig(
            transcript_filtering_config=TranscriptFilteringConfig(replacements=replacements)
        )
        result = config.to_dict()
        assert result["transcript_filtering_config"] == {
            "replacements": replacements,
        }

    def test_replacements_absent_when_none(self):
        config = TranscriptionConfig(
            transcript_filtering_config=TranscriptFilteringConfig(remove_disfluencies=True)
        )
        result = config.to_dict()
        assert "replacements" not in result["transcript_filtering_config"]

    def test_replacements_and_remove_disfluencies_together(self):
        replacements = [{"from": "gonna", "to": "going to"}]
        config = TranscriptionConfig(
            transcript_filtering_config=TranscriptFilteringConfig(
                remove_disfluencies=True, replacements=replacements
            )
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
