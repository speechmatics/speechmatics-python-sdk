import pytest

from speechmatics.agent_stt import Model
from speechmatics.agent_stt import TranscriptionConfig
from speechmatics.agent_stt import TurnConfig
from speechmatics.agent_stt import TurnDetectionMode


def test_service_vad_is_the_default():
    assert TurnConfig().to_dict() == {"turn_detection_mode": "vad"}


def test_external_mode_selects_external_turn_detection():
    assert TurnConfig(turn_detection_mode=TurnDetectionMode.EXTERNAL).to_dict() == {"turn_detection_mode": "external"}


def test_min_turn_silence_omitted_by_default():
    """Left out so the service applies its own default of 0.2 seconds."""
    assert "min_turn_silence" not in TurnConfig().to_dict()


@pytest.mark.parametrize("value", [0.5, 1, 3.0])
def test_min_turn_silence_sent_when_set(value):
    assert TurnConfig(min_turn_silence=value).to_dict() == {"turn_detection_mode": "vad", "min_turn_silence": value}


def test_min_turn_silence_conflicts_with_external_mode():
    """The service closes the session with 1008 for this, so fail before connecting."""
    with pytest.raises(ValueError, match="EXTERNAL"):
        TurnConfig(turn_detection_mode=TurnDetectionMode.EXTERNAL, min_turn_silence=1.0)


@pytest.mark.parametrize("value", [0, -0.5, float("nan"), float("inf"), True, "1.0"])
def test_min_turn_silence_rejects_values_that_are_not_a_positive_number(value):
    with pytest.raises(ValueError, match="min_turn_silence"):
        TurnConfig(min_turn_silence=value)


def test_turn_detection_is_not_in_the_transcription_config():
    """transcription_config is additionalProperties: false, so neither key may appear there."""
    config = TranscriptionConfig(language="en").to_dict()
    assert "turn_detection_mode" not in config
    assert "vad_config" not in config


def test_model_defaults_to_linden_1():
    assert TranscriptionConfig().to_dict()["model"] == "linden-1"


def test_model_sent_when_given():
    assert TranscriptionConfig(model=Model.LINDEN_1).to_dict()["model"] == Model.LINDEN_1


def test_model_omitted_when_operating_point_is_used():
    """The deprecated operating_point must not arrive alongside a defaulted model."""
    with pytest.warns(DeprecationWarning):
        config = TranscriptionConfig(operating_point="enhanced")
    assert "model" not in config.to_dict()
    assert config.to_dict()["operating_point"] == "enhanced"


def test_rt_fields_still_work():
    config = TranscriptionConfig(language="es", diarization="speaker", enable_partials=True, max_delay=1.5)
    result = config.to_dict()
    assert result["language"] == "es"
    assert result["diarization"] == "speaker"
    assert result["enable_partials"] is True
    assert result["max_delay"] == 1.5


def test_emit_sentences_omitted_by_default():
    """Left out so the service applies its own default of false."""
    assert "emit_sentences" not in TranscriptionConfig(language="en").to_dict()


@pytest.mark.parametrize("value", [True, False])
def test_emit_sentences_sent_when_set(value):
    assert TranscriptionConfig(language="en", emit_sentences=value).to_dict()["emit_sentences"] is value


def test_model_and_operating_point_conflict():
    with pytest.raises(ValueError):
        TranscriptionConfig(model=Model.LINDEN_1, operating_point="enhanced")


def test_operating_point_deprecated():
    with pytest.warns(DeprecationWarning):
        TranscriptionConfig(operating_point="enhanced")
