from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field
from enum import Enum
from math import isfinite
from typing import Any
from typing import Optional
from typing import Union
from typing import cast
from warnings import warn

from speechmatics.rt import TranscriptionConfig as RTTranscriptionConfig

DEFAULT_SAMPLE_RATE = 16000
SUPPORTED_SAMPLE_RATES = (8000, 16000)
DEFAULT_CHUNK_SIZE = 1024
DEFAULT_WORD_DELIMITER = " "


class Model(str, Enum):
    """
    Models available on the Agent STT service.

    Attributes:
        LINDEN_1: The first Agent STT model.
    """

    LINDEN_1 = "linden-1"


DEFAULT_MODEL = Model.LINDEN_1

_UNSET = cast(Model, object())


class ClientMessageType(str, Enum):
    """
    Message types that can be sent from client to the Agent STT service.

    Attributes:
        START_RECOGNITION: Starts the session, carrying the audio and transcription config.
        END_OF_STREAM: Signals that no more audio will be sent.
        FORCE_END_OF_UTTERANCE: Closes the current turn immediately, flushing the buffered
            segment. Sent by clients that run their own VAD.
        GET_SPEAKERS: Requests the session's speaker data.
    """

    START_RECOGNITION = "StartRecognition"
    END_OF_STREAM = "EndOfStream"
    FORCE_END_OF_UTTERANCE = "ForceEndOfUtterance"
    GET_SPEAKERS = "GetSpeakers"


class ServerMessageType(str, Enum):
    """
    Message types that can be received from the Agent STT service.

    The service emits its own segment, speech and turn messages, and passes the RT engine's
    messages through unchanged.

    Attributes:
        RECOGNITION_STARTED: Session accepted; carries the session id and language pack info.
        AUDIO_ADDED: Audio frame acknowledged.
        ADD_SEGMENT: A finalized segment, closed at a turn or content boundary.
        ADD_PARTIAL_SEGMENT: Interim preview of the segment being built.
        SPEECH_STARTED: The service's VAD detected speech onset.
        SPEECH_ENDED: The service's VAD detected speech offset.
        START_OF_TURN: The service's turn detection opened a turn.
        END_OF_TURN: The service's turn detection closed a turn.
        END_OF_TRANSCRIPT: The service has finished sending messages.
        SPEAKERS_RESULT: Response to GetSpeakers.
        INFO: Informational message.
        WARNING: Warning; the session continues, possibly with adjusted config.
        ERROR: Error; the session is over.

    Examples:
        >>> @client.on(ServerMessageType.ADD_SEGMENT)
        >>> def handle_segment(message):
        ...     print(message["segment"]["transcript"])
    """

    RECOGNITION_STARTED = "RecognitionStarted"
    AUDIO_ADDED = "AudioAdded"
    ADD_SEGMENT = "AddSegment"
    ADD_PARTIAL_SEGMENT = "AddPartialSegment"
    SPEECH_STARTED = "SpeechStarted"
    SPEECH_ENDED = "SpeechEnded"
    START_OF_TURN = "StartOfTurn"
    END_OF_TURN = "EndOfTurn"
    END_OF_TRANSCRIPT = "EndOfTranscript"
    SPEAKERS_RESULT = "SpeakersResult"
    INFO = "Info"
    WARNING = "Warning"
    ERROR = "Error"


SEGMENT_MESSAGES = (ServerMessageType.ADD_SEGMENT, ServerMessageType.ADD_PARTIAL_SEGMENT)

TIMED_MESSAGES = (
    ServerMessageType.SPEECH_STARTED,
    ServerMessageType.SPEECH_ENDED,
    ServerMessageType.START_OF_TURN,
    ServerMessageType.END_OF_TURN,
)


class TurnDetectionMode(str, Enum):
    """
    Which mechanism closes a turn. This SDK never detects turn boundaries itself.

    The mode names the mechanism rather than the side it runs on, so a second service-side
    mechanism - smart turn, once the service implements it - joins as another member without
    changing what the existing ones mean.

    Attributes:
        VAD: The service's own VAD closes turns, emitting SpeechStarted, SpeechEnded,
            StartOfTurn and EndOfTurn, and closing segments itself.
        EXTERNAL: The application closes each turn by calling `finalize()`, which sends
            ForceEndOfUtterance with an audio timestamp. Whatever produced that signal is up to
            the application - a VAD, a turn model, or a push-to-talk button - so a host
            framework's own endpointing (Pipecat, LiveKit, ...) works unchanged.
    """

    VAD = "vad"
    EXTERNAL = "external"


@dataclass
class TurnConfig:
    """
    Turn-taking config for the session.

    A sibling of the transcription config on the wire, not a member of it, and fixed for the
    life of the session: the service takes it on StartRecognition only.

    Attributes:
        turn_detection_mode: Which mechanism closes a turn: the service's VAD, or the
            application.
        min_turn_silence: Seconds of silence after speech ends that the VAD waits for before it
            ends the turn. A longer wait suits speakers who pause mid-thought, at the cost of
            each turn closing later. The service allows up to 3 seconds and defaults to 0.2
            when this is None. Only the VAD closes turns on its own, so setting it with
            `TurnDetectionMode.EXTERNAL` raises ValueError.

    Raises:
        ValueError: If `min_turn_silence` is not a positive, finite number, or is set with
            `TurnDetectionMode.EXTERNAL`.

    Examples:
        External endpointing (Pipecat, LiveKit):
            >>> turn_config = TurnConfig(turn_detection_mode=TurnDetectionMode.EXTERNAL)

        Wait for a second of silence before ending a turn:
            >>> turn_config = TurnConfig(min_turn_silence=1.0)
    """

    turn_detection_mode: TurnDetectionMode = TurnDetectionMode.VAD
    min_turn_silence: Optional[float] = None

    def __post_init__(self) -> None:
        # The mode decides which of the other fields apply, so each mode validates its own.
        if self.turn_detection_mode is TurnDetectionMode.VAD:
            self._validate_vad()
        elif self.turn_detection_mode is TurnDetectionMode.EXTERNAL:
            self._validate_external()

    def _validate_vad(self) -> None:
        if self.min_turn_silence is None:
            return
        if (
            isinstance(self.min_turn_silence, bool)
            or not isinstance(self.min_turn_silence, (int, float))
            or not isfinite(self.min_turn_silence)
            or self.min_turn_silence <= 0
        ):
            raise ValueError(f"'min_turn_silence' must be a positive number of seconds, got {self.min_turn_silence!r}.")

    def _validate_external(self) -> None:
        if self.min_turn_silence is not None:
            raise ValueError("'min_turn_silence' is not supported with TurnDetectionMode.EXTERNAL.")

    def to_dict(self) -> dict[str, Any]:
        """
        Convert to the wire form of `StartRecognition.turn_config`.

        Returns:
            The turn-taking config the service reads. `min_turn_silence` is left out when None,
            so the service applies its own default.
        """
        result: dict[str, Any] = {"turn_detection_mode": self.turn_detection_mode.value}
        if self.min_turn_silence is not None:
            result["min_turn_silence"] = self.min_turn_silence
        return result


@dataclass
class AdditionalVocabEntry:
    """
    A word to bias the engine towards, optionally with pronunciation hints.

    Attributes:
        content: The word or phrase.
        sounds_like: Alternative pronunciations, written as they sound.

    Examples:
        >>> AdditionalVocabEntry(content="Speechmatics", sounds_like=["speech matics"])
    """

    content: str
    sounds_like: Optional[list[str]] = None


@dataclass
class TranscriptionConfig(RTTranscriptionConfig):
    """
    Transcription config for the Agent STT service.

    Extends the RT transcription config with the service's own model names. Turn taking is
    configured separately, in `TurnConfig`. See `speechmatics.rt.TranscriptionConfig` for the
    inherited fields.

    Attributes:
        additional_vocab: Words to bias the engine towards, as `AdditionalVocabEntry` objects
            or raw dicts.
        model: Agent STT model to transcribe with. Defaults to `DEFAULT_MODEL`.
        emit_sentences: Split a segment after each end-of-sentence punctuation mark (such as
            `.`, `?` or `!`), so each segment carries a single sentence. For example,
            "Hi there. How are you?" arrives as two segments rather than one. Fixed for the
            life of the session. Defaults to False service-side.

    Examples:
        >>> transcription_config = TranscriptionConfig(language="en", enable_partials=True)

        One sentence per segment:
            >>> transcription_config = TranscriptionConfig(language="en", emit_sentences=True)
    """

    model: Model = _UNSET
    additional_vocab: Optional[list[Union[AdditionalVocabEntry, dict[str, Any]]]] = None
    emit_sentences: Optional[bool] = None

    def __post_init__(self) -> None:
        if self.model is not _UNSET and self.operating_point is not None:  # type: ignore[unreachable]
            raise ValueError("Cannot specify both 'model' and 'operating_point'. Use 'model' instead.")
        if self.model is _UNSET and self.operating_point is None:
            self.model = DEFAULT_MODEL
        if self.operating_point is not None:
            warn("'operating_point' is deprecated, use 'model' instead.", DeprecationWarning, stacklevel=2)

    def to_dict(self) -> dict[str, Any]:
        """
        Convert to the wire form of `StartRecognition.transcription_config`.

        Returns:
            The config as a dict, excluding None values.
        """
        result: dict[str, Any] = super().to_dict()
        if self.model is _UNSET:
            result.pop("model", None)
        return result


@dataclass
class Segment:
    """
    A segment of transcript, the unit the Agent STT service works in.

    Attributes:
        transcript: The rendered segment text.
        start_time: Segment start in seconds from the start of the session.
        end_time: Segment end in seconds from the start of the session.
        speaker: Speaker label (e.g. "S1"), when diarization attributed one.
        is_final: True for AddSegment, False for AddPartialSegment.
    """

    transcript: str
    start_time: float = 0.0
    end_time: float = 0.0
    speaker: Optional[str] = None
    is_final: bool = True

    @classmethod
    def from_message(cls, message: dict[str, Any]) -> Segment:
        """Create a Segment from an AddSegment or AddPartialSegment message."""
        segment = message.get("segment") or {}
        metadata = message.get("metadata") or {}
        return cls(
            transcript=segment.get("transcript", ""),
            start_time=metadata.get("start_time", 0.0),
            end_time=metadata.get("end_time", 0.0),
            speaker=segment.get("speaker"),
            is_final=message.get("message") == ServerMessageType.ADD_SEGMENT,
        )


@dataclass
class TimedEvent:
    """
    A speech or turn event from the service, reduced to its single timestamp.

    Attributes:
        message: The message type (SpeechStarted, SpeechEnded, StartOfTurn, EndOfTurn).
        time: The event time in seconds from the start of the session.
    """

    message: str
    time: float = 0.0

    @classmethod
    def from_message(cls, message: dict[str, Any]) -> TimedEvent:
        """Create a TimedEvent from a speech or turn message."""
        metadata = message.get("metadata") or {}
        time = metadata.get("start_time", metadata.get("end_time", 0.0))
        return cls(message=message.get("message", ""), time=time)


@dataclass
class LanguagePackInfo:
    """
    Language pack details reported in RecognitionStarted.

    Attributes:
        language_description: Human-readable language name.
        word_delimiter: The separator between words for this language, used when joining
            segments into a transcript.
        writing_direction: "ltr" or "rtl".
        itn: Whether inverse text normalization is applied.
        adapted: Whether the language pack is adapted.
    """

    language_description: str = ""
    word_delimiter: str = DEFAULT_WORD_DELIMITER
    writing_direction: str = "ltr"
    itn: bool = True
    adapted: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> LanguagePackInfo:
        """Create LanguagePackInfo from the RecognitionStarted language_pack_info block."""
        return cls(
            language_description=data.get("language_description", ""),
            word_delimiter=data.get("word_delimiter", DEFAULT_WORD_DELIMITER),
            writing_direction=data.get("writing_direction", "ltr"),
            itn=data.get("itn", True),
            adapted=data.get("adapted", False),
        )


@dataclass
class SessionInfo:
    """
    State of the current Agent STT session.

    Attributes:
        request_id: Client-generated id for this session.
        session_id: Service-assigned session id, set once RecognitionStarted arrives.
        language_pack_info: Language pack reported in RecognitionStarted.
    """

    request_id: str
    session_id: Optional[str] = None
    language_pack_info: LanguagePackInfo = field(default_factory=LanguagePackInfo)
