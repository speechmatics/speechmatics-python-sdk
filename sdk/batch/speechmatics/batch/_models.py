"""
Models for the Speechmatics Batch SDK.

This module contains all data models, enums, and configuration classes used
throughout the Speechmatics Batch Speech Recognition SDK. These models
provide type-safe interfaces for configuration, job management, and
result handling based on the official Speechmatics API schema.
"""

from __future__ import annotations

from dataclasses import asdict
from dataclasses import dataclass
from enum import Enum
from typing import Any
from typing import Optional
from typing import Union
from typing import cast
from warnings import warn

from typing_extensions import deprecated


class JobType(str, Enum):
    """Job type enumeration."""

    TRANSCRIPTION = "transcription"
    ALIGNMENT = "alignment"


class JobStatus(str, Enum):
    """
    Status values for batch transcription jobs.

    These enum values represent the different states a job can be in
    during the batch transcription.
    """

    CREATED = "created"
    RUNNING = "running"
    DONE = "done"
    REJECTED = "rejected"
    DELETED = "deleted"


@deprecated("Use Model instead")
class OperatingPoint(str, Enum):
    """Operating point options for transcription."""

    ENHANCED = "enhanced"
    STANDARD = "standard"
    MELIA_1 = "melia-1"
    OAK_1 = "oak-1"


class Model(str, Enum):
    """Operating point options for transcription."""

    ENHANCED = "enhanced"
    STANDARD = "standard"
    MELIA_1 = "melia-1"
    OAK_1 = "oak-1"


class NotificationContents(str, Enum):
    """Notification content options."""

    DATA = "data"
    TEXT = "text"
    JOBINFO = "jobinfo"
    TRANSCRIPT = "transcript"
    TRANSCRIPT_JSON_V2 = "transcript.json-v2"
    TRANSCRIPT_TXT = "transcript.txt"
    TRANSCRIPT_SRT = "transcript.srt"
    ALIGNMENT = "alignment"
    ALIGNMENT_WORD_START_AND_END = "alignment.word_start_and_end"
    ALIGNMENT_ONE_PER_LINE = "alignment.one_per_line"


class NotificationMethod(str, Enum):
    "Notification method."

    POST = "post"
    PUT = "put"


class FormatType(str, Enum):
    """Output format types for transcript retrieval."""

    JSON = "json"
    TXT = "txt"
    SRT = "srt"


class RedactionEntityClass(str, Enum):
    """
    Entity classes that can be redacted with PII Redaction.

    Each value is either a group (e.g. ``PII``, ``PCI``, ``HEALTH``, ``GDPR``) or a
    specific entity type (e.g. ``NAME_GIVEN``, ``DOB``, ``CREDIT_CARD``). A general
    type such as ``NAME`` or ``LOCATION`` also covers its more specific types
    (e.g. ``NAME_GIVEN``, ``LOCATION_CITY``).

    ``RedactionConfig.entity_classes`` also accepts plain strings, so classes added
    to the API after this SDK version was released can still be used.
    """

    # Groups
    PII = "pii"
    PCI = "pci"
    HEALTH = "health"
    GDPR = "gdpr"
    GDPR_SENSITIVE = "gdpr_sensitive"
    HIPAA_SAFE_HARBOR = "hipaa_safe_harbor"
    CPRA = "cpra"
    QUEBEC_PRIVACY_ACT = "quebec_privacy_act"
    APPI = "appi"
    APPI_SENSITIVE = "appi_sensitive"

    # Specific entity types
    ACCOUNT_NUMBER = "account_number"
    AGE = "age"
    DATE = "date"
    DATE_INTERVAL = "date_interval"
    DOB = "dob"
    DRIVER_LICENSE = "driver_license"
    DURATION = "duration"
    EMAIL_ADDRESS = "email_address"
    EVENT = "event"
    FILENAME = "filename"
    GENDER = "gender"
    HEALTHCARE_NUMBER = "healthcare_number"
    IP_ADDRESS = "ip_address"
    LANGUAGE = "language"
    LOCATION = "location"
    LOCATION_ADDRESS = "location_address"
    LOCATION_ADDRESS_STREET = "location_address_street"
    LOCATION_CITY = "location_city"
    LOCATION_COORDINATE = "location_coordinate"
    LOCATION_COUNTRY = "location_country"
    LOCATION_STATE = "location_state"
    LOCATION_ZIP = "location_zip"
    MARITAL_STATUS = "marital_status"
    MONEY = "money"
    NAME = "name"
    NAME_FAMILY = "name_family"
    NAME_GIVEN = "name_given"
    NAME_MEDICAL_PROFESSIONAL = "name_medical_professional"
    NUMERICAL_PII = "numerical_pii"
    OCCUPATION = "occupation"
    ORGANIZATION = "organization"
    ORGANIZATION_ID = "organization_id"
    ORGANIZATION_MEDICAL_FACILITY = "organization_medical_facility"
    ORIGIN = "origin"
    PASSPORT_NUMBER = "passport_number"
    PASSWORD = "password"
    PHONE_NUMBER = "phone_number"
    PHYSICAL_ATTRIBUTE = "physical_attribute"
    POLITICAL_AFFILIATION = "political_affiliation"
    RELIGION = "religion"
    SEXUALITY = "sexuality"
    SSN = "ssn"
    SSN_IN_AADHAAR = "ssn_in_aadhaar"
    TIME = "time"
    URL = "url"
    USERNAME = "username"
    VEHICLE_ID = "vehicle_id"
    ZODIAC_SIGN = "zodiac_sign"
    BLOOD_TYPE = "blood_type"
    CONDITION = "condition"
    DOSE = "dose"
    DRUG = "drug"
    INJURY = "injury"
    MEDICAL_PROCESS = "medical_process"
    STATISTICS = "statistics"
    BANK_ACCOUNT = "bank_account"
    CREDIT_CARD = "credit_card"
    CREDIT_CARD_EXPIRATION = "credit_card_expiration"
    CVV = "cvv"
    ROUTING_NUMBER = "routing_number"


_UNSET = cast(Model, object())


@dataclass
class TranscriptionConfig:
    """
    Configuration for transcription behavior and features.

    Attributes:
        language: ISO 639-1 language code (e.g., "en", "es", "fr").
            defaults to "en"
        model: Which acoustic model to use.
            defaults to "enhanced"
        output_locale: RFC-5646 language code for transcript output.
        diarization: Type of diarization to use. Options: "none", "speaker".
        additional_vocab: Additional vocabulary for better recognition.
        punctuation_overrides: Custom punctuation configuration.
        domain: Request a language pack optimized for a specific domain (e.g. 'medical')
        enable_entities: Whether to enable entity detection.
        speaker_diarization_config: Configuration for speaker diarization.
        channel_diarization_labels: Labels for channel diarization.
        enable_partials: Enable partial transcript results.
        max_delay: Maximum delay for transcript delivery.
        max_delay_mode: Mode for handling max delay.
        transcript_filtering_config: Configuration for filtering transcription.
            defaults to None.
        audio_filtering_config: Configuration for limiting the transcription of quiet audio.
            Defaults to None.
        language_hints: List of languages that are most likely to appear in your audio.
            Recognition is restricted to these languages, which improves accuracy on multilingual
            audio. Typically used with ``language="multi"``. Hints take precedence over ``language``,
            so the transcript may not contain the language named there.
            Applicable only for the next-gen models (e.g. melia-1, oak-1).
        language_hints_strict: Controls how strictly ``language_hints`` is applied, and is only valid
            alongside it.
            Only ``True`` is currently supported: the transcript will contain only the languages
            specified in ``language_hints``. This is also what happens when it is left unset.
            ``False`` is reserved for biasing recognition toward the hinted languages while still
            allowing other languages to be detected, which the models do not implement yet.
        entities_config: Configuration for Entity Detection. Set
            ``EntitiesConfig(detect_advanced_entities=True)`` together with ``enable_entities=True``
            to detect entities such as names, dates of birth and credit card numbers.
        enable_redaction: Enable PII Redaction: matching entity values are replaced throughout the
            transcript with a label based on their entity class (e.g. "[name_given]"). Must be set
            together with ``redaction_config``.
        redaction_config: Configuration for PII Redaction, specifying which entity classes to redact.
            Required, and only applied, when ``enable_redaction`` is True.
    """

    language: str = "en"
    model: Model = _UNSET
    output_locale: Optional[str] = None
    diarization: Optional[str] = None
    additional_vocab: Optional[list[dict[str, Any]]] = None
    punctuation_overrides: Optional[dict[str, Any]] = None
    domain: Optional[str] = None
    enable_entities: Optional[bool] = None
    speaker_diarization_config: Optional[dict[str, Any]] = None
    channel_diarization_labels: Optional[list[str]] = None
    enable_partials: Optional[bool] = None
    max_delay: Optional[float] = None
    max_delay_mode: Optional[str] = None
    transcript_filtering_config: Optional[TranscriptFilteringConfig] = None
    audio_filtering_config: Optional[AudioFilteringConfig] = None
    operating_point: Optional[OperatingPoint] = None
    language_hints: Optional[list[str]] = None
    language_hints_strict: Optional[bool] = None
    entities_config: Optional[EntitiesConfig] = None
    enable_redaction: Optional[bool] = None
    redaction_config: Optional[RedactionConfig] = None

    def __post_init__(self) -> None:
        if self.model is not _UNSET and self.operating_point is not None:
            raise ValueError("Cannot specify both 'model' and 'operating_point'. Use 'model' instead.")
        if self.model is _UNSET and self.operating_point is None:
            self.model = Model.ENHANCED
        if self.operating_point is not None:
            warn(
                "'operating_point' is deprecated, use 'model' instead.",
                DeprecationWarning,
                stacklevel=2,
            )

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {k: v for k, v in asdict(self).items() if v is not None}
        if self.model is _UNSET:
            result.pop("model", None)
        if self.transcript_filtering_config is not None:
            result["transcript_filtering_config"] = self.transcript_filtering_config.to_dict()
        if self.audio_filtering_config is not None:
            result["audio_filtering_config"] = self.audio_filtering_config.to_dict()
        if self.entities_config is not None:
            result["entities_config"] = self.entities_config.to_dict()
        if self.redaction_config is not None:
            result["redaction_config"] = self.redaction_config.to_dict()
        return result


@dataclass
class OutputConfig:
    """Configuration for output formatting."""

    generate_lattice: Optional[bool] = None
    srt_overrides: Optional[dict[str, Any]] = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary, excluding None values."""
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class AlignmentConfig:
    """Configuration for alignment jobs."""

    language: str

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class FetchData:
    """Batch: Optional configuration for fetching file for transcription."""

    url: str
    """URL to fetch"""

    auth_headers: Optional[list[str]] = None
    """
    A list of additional headers to be added to the input fetch request
    when using http or https. This is intended to support authentication or
    authorization, for example by supplying an OAuth2 bearer token
    """

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary, excluding None values."""
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class NotificationConfig:
    """Configuration for job completion notifications."""

    url: str
    contents: Optional[list[NotificationContents]] = None
    auth_headers: Optional[list[str]] = None
    method: Optional[NotificationMethod] = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary, excluding None values."""
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class TrackingConfig:
    """Configuration for job tracking metadata."""

    title: Optional[str] = None
    reference: Optional[str] = None
    tags: Optional[list[str]] = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary, excluding None values."""
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class TranslationConfig:
    """Configuration for translation features."""

    target_languages: list[str]
    enable_partials: Optional[bool] = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary, excluding None values."""
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class LanguageIdentificationConfig:
    """Configuration for language identification."""

    expected_languages: Optional[list[str]] = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary, excluding None values."""
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class SummarizationConfig:
    """Configuration for summarization features."""

    content_type: Optional[str] = None
    summary_length: Optional[str] = None
    summary_type: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary, excluding None values."""
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class SentimentAnalysisConfig:
    """Configuration for sentiment analysis."""

    enable_sentiment: bool = True

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class TopicDetectionConfig:
    """Configuration for topic detection."""

    topics: Optional[list[str]] = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary, excluding None values."""
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class AutoChaptersConfig:
    """Configuration for automatic chapter generation."""

    enable_chapters: bool = True

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class AudioEventsConfig:
    """Configuration for audio event detection."""

    types: Optional[list[str]] = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary, excluding None values."""
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class TranscriptFilteringConfig:
    """Configuration for transcript filtering.

    Attributes:
        remove_disfluencies: Whether to remove disfluencies from the transcript. None (the default) leaves it to
            the server's default.
        replacements: Replacements to make in the transcript, as {"from": ..., "to": ...} pairs.
    """

    remove_disfluencies: Optional[bool] = None
    replacements: Optional[list[dict[str, str]]] = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary, excluding None values."""
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class AudioFilteringConfig:
    """Configuration for limiting the transcription of quiet audio. 'volume_threshold' supports a range of 0 - 100 where 0 does not filter any audio and 100 removes all audio."""

    volume_threshold: float = 0

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class EntitiesConfig:
    """Configuration for Entity Detection.

    Attributes:
        detect_advanced_entities: Must be set together with ``enable_entities=True``. When True,
            Entity Detection is used instead of smart formatting entities: entities such as names,
            dates of birth and credit card numbers are returned, each with its specific
            ``entity_class`` (e.g. "name_given", "dob"). Spoken and written forms are not available
            with Entity Detection.
    """

    detect_advanced_entities: Optional[bool] = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary, excluding None values."""
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class RedactionConfig:
    """Configuration for PII Redaction.

    Attributes:
        entity_classes: Entity classes to redact. Each value is either a group (e.g. "pii", "pci",
            "health", "gdpr") or a specific entity type (e.g. "name_given", "dob", "credit_card"),
            and the two can be mixed. Accepts ``RedactionEntityClass`` values or plain strings.
    """

    entity_classes: list[Union[RedactionEntityClass, str]]

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary, with entity classes as plain strings."""
        return {
            "entity_classes": [ec.value if isinstance(ec, RedactionEntityClass) else ec for ec in self.entity_classes]
        }


@dataclass
class JobConfig:
    """
    Complete configuration for batch transcription jobs.

    This class defines the comprehensive job configuration including all
    available features and settings supported by the Speechmatics API.

    Attributes:
        type: Type of job (transcription or alignment).
        fetch_data: Configuration for fetching an audio file for transcription.
        transcription_config: Configuration for transcription behavior.
        alignment_config: Configuration for alignment jobs.
        notification_config: Webhook notification configuration.
        tracking: Job tracking metadata.
        translation_config: Translation configuration.
        language_identification_config: Language identification settings.
        summarization_config: Summarization settings.
        sentiment_analysis_config: Sentiment analysis settings.
        topic_detection_config: Topic detection settings.
        auto_chapters_config: Auto chapters settings.
        audio_events_config: Audio events detection settings.
        output_config: Output configuration.
    """

    type: JobType
    fetch_data: Optional[FetchData] = None
    transcription_config: Optional[TranscriptionConfig] = None
    alignment_config: Optional[AlignmentConfig] = None
    notification_config: Optional[list[NotificationConfig]] = None
    tracking: Optional[TrackingConfig] = None
    translation_config: Optional[TranslationConfig] = None
    language_identification_config: Optional[LanguageIdentificationConfig] = None
    summarization_config: Optional[SummarizationConfig] = None
    sentiment_analysis_config: Optional[SentimentAnalysisConfig] = None
    topic_detection_config: Optional[TopicDetectionConfig] = None
    auto_chapters_config: Optional[AutoChaptersConfig] = None
    audio_events_config: Optional[AudioEventsConfig] = None
    output_config: Optional[OutputConfig] = None

    def to_dict(self) -> dict[str, Any]:
        """Convert job config to dictionary for API submission."""
        config: dict[str, Any] = {"type": self.type.value}

        if self.fetch_data:
            config["fetch_data"] = self.fetch_data.to_dict()
        if self.transcription_config:
            config["transcription_config"] = self.transcription_config.to_dict()
        if self.alignment_config:
            config["alignment_config"] = self.alignment_config.to_dict()
        if self.notification_config:
            config["notification_config"] = [nc.to_dict() for nc in self.notification_config]
        if self.tracking:
            config["tracking"] = self.tracking.to_dict()
        if self.translation_config:
            config["translation_config"] = self.translation_config.to_dict()
        if self.language_identification_config:
            config["language_identification_config"] = self.language_identification_config.to_dict()
        if self.summarization_config:
            config["summarization_config"] = self.summarization_config.to_dict()
        if self.sentiment_analysis_config:
            config["sentiment_analysis_config"] = self.sentiment_analysis_config.to_dict()
        if self.topic_detection_config:
            config["topic_detection_config"] = self.topic_detection_config.to_dict()
        if self.auto_chapters_config:
            config["auto_chapters_config"] = self.auto_chapters_config.to_dict()
        if self.audio_events_config:
            config["audio_events_config"] = self.audio_events_config.to_dict()
        if self.output_config:
            config["output_config"] = self.output_config.to_dict()
        return config

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> JobConfig:
        """Create JobConfig from dictionary."""
        job_type = JobType(data["type"])

        transcription_config = None
        if "transcription_config" in data:
            tc_data = data["transcription_config"].copy()
            if "transcript_filtering_config" in tc_data and isinstance(tc_data["transcript_filtering_config"], dict):
                tc_data["transcript_filtering_config"] = TranscriptFilteringConfig(
                    **tc_data["transcript_filtering_config"]
                )
            if "audio_filtering_config" in tc_data and isinstance(tc_data["audio_filtering_config"], dict):
                tc_data["audio_filtering_config"] = AudioFilteringConfig(**tc_data["audio_filtering_config"])
            if "entities_config" in tc_data and isinstance(tc_data["entities_config"], dict):
                tc_data["entities_config"] = EntitiesConfig(**tc_data["entities_config"])
            if "redaction_config" in tc_data and isinstance(tc_data["redaction_config"], dict):
                tc_data["redaction_config"] = RedactionConfig(**tc_data["redaction_config"])
            transcription_config = TranscriptionConfig(**tc_data)

        alignment_config = None
        if "alignment_config" in data:
            ac_data = data["alignment_config"]
            alignment_config = AlignmentConfig(**ac_data)

        notification_config = None
        if "notification_config" in data:
            nc_data = data["notification_config"]
            notification_config = [NotificationConfig(**nc) for nc in nc_data]

        tracking = None
        if "tracking" in data:
            tracking_data = data["tracking"]
            tracking = TrackingConfig(**tracking_data)

        translation_config = None
        if "translation_config" in data:
            tr_data = data["translation_config"]
            translation_config = TranslationConfig(**tr_data)

        language_identification_config = None
        if "language_identification_config" in data:
            li_data = data["language_identification_config"]
            language_identification_config = LanguageIdentificationConfig(**li_data)

        summarization_config = None
        if "summarization_config" in data:
            sum_data = data["summarization_config"]
            summarization_config = SummarizationConfig(**sum_data)

        sentiment_analysis_config = None
        if "sentiment_analysis_config" in data:
            sa_data = data["sentiment_analysis_config"]
            sentiment_analysis_config = SentimentAnalysisConfig(**sa_data)

        topic_detection_config = None
        if "topic_detection_config" in data:
            td_data = data["topic_detection_config"]
            topic_detection_config = TopicDetectionConfig(**td_data)

        auto_chapters_config = None
        if "auto_chapters_config" in data:
            ac_data = data["auto_chapters_config"]
            auto_chapters_config = AutoChaptersConfig(**ac_data)

        audio_events_config = None
        if "audio_events_config" in data:
            ae_data = data["audio_events_config"]
            audio_events_config = AudioEventsConfig(**ae_data)

        fetch_data = None
        if "fetch_data" in data:
            fd_data = data["fetch_data"]
            fetch_data = FetchData(**fd_data)

        output_config = None
        if "output_config" in data:
            oc_data = data["output_config"]
            output_config = OutputConfig(**oc_data)

        return cls(
            type=job_type,
            fetch_data=fetch_data,
            transcription_config=transcription_config,
            alignment_config=alignment_config,
            notification_config=notification_config,
            tracking=tracking,
            translation_config=translation_config,
            language_identification_config=language_identification_config,
            summarization_config=summarization_config,
            sentiment_analysis_config=sentiment_analysis_config,
            topic_detection_config=topic_detection_config,
            auto_chapters_config=auto_chapters_config,
            audio_events_config=audio_events_config,
            output_config=output_config,
        )


@dataclass
class JobDetailError:
    """Represents a job processing error."""

    message: str
    timestamp: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> JobDetailError:
        """Create JobDetailError from dictionary."""
        return cls(message=data["message"], timestamp=data["timestamp"])


@dataclass
class JobInfo:
    """
    Job information as it appears in transcript responses.

    This class represents the job metadata included in transcript
    responses, which has a different structure than JobDetails.

    Attributes:
        id: Unique job identifier.
        created_at: Job creation timestamp in UTC.
        data_name: Original filename of the submitted audio file.
        duration: Duration of the audio file in seconds.
        text_name: Name of the text file (if applicable).
        tracking: Tracking metadata with title, reference, tags, and details.
    """

    id: str
    created_at: str
    data_name: str
    duration: Optional[float] = None
    text_name: Optional[str] = None
    tracking: Optional[dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> JobInfo:
        """Create JobInfo from API response dictionary."""
        return cls(
            id=data["id"],
            created_at=data["created_at"],
            data_name=data["data_name"],
            duration=data.get("duration"),
            text_name=data.get("text_name"),
            tracking=data.get("tracking"),
        )


@dataclass
class JobDetails:
    """
    Complete information about a batch transcription job.

    This class represents the full job state and metadata as returned
    by the Speechmatics API, including timestamps, configuration, and
    error information.

    Attributes:
        id: Unique job identifier.
        status: Current job status.
        created_at: Job creation timestamp in UTC.
        data_name: Original filename of the submitted audio file.
        duration: Duration of the audio file in seconds.
        config: Complete job configuration used.
        errors: List of errors encountered during job processing.
        transcript: Transcript embedded by the server when a synchronous
            (``wait``) request completed before the wait elapsed. None
            otherwise, including for jobs that are still running.
    """

    id: str
    status: JobStatus
    created_at: str
    data_name: str
    duration: Optional[float] = None
    config: Optional[JobConfig] = None
    errors: Optional[list[JobDetailError]] = None
    transcript: Optional[Union[Transcript, str]] = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> JobDetails:
        """Create JobDetails from API response dictionary."""
        config = None
        if "config" in data and data["config"]:
            config = JobConfig.from_dict(data["config"])

        errors: list[JobDetailError] = []
        if "errors" in data and data["errors"]:
            errors = [JobDetailError.from_dict(error) for error in data["errors"]]

        # A job whose server-side wait elapsed returns only an id and a status.
        return cls(
            id=data["id"],
            status=JobStatus(data["status"]) if data.get("status") else JobStatus.RUNNING,
            created_at=data.get("created_at", ""),
            data_name=data.get("data_name", ""),
            duration=data.get("duration"),
            config=config,
            errors=errors,
        )


@dataclass
class RecognitionMetadata:
    """
    Metadata about the recognition process.

    This class contains comprehensive metadata returned with transcript
    responses, including configuration, errors, and processing information.

    Attributes:
        created_at: Creation timestamp in UTC.
        type: Type of processing (e.g., "alignment", "transcription").
        transcription_config: Configuration used for transcription.
        orchestrator_version: Version of the orchestrator service.
        translation_errors: List of translation processing errors.
        summarization_errors: List of summarization processing errors.
        sentiment_analysis_errors: List of sentiment analysis errors.
        topic_detection_errors: List of topic detection errors.
        auto_chapters_errors: List of auto chapters processing errors.
        alignment_config: Configuration used for alignment.
        output_config: Output formatting configuration.
        language_pack_info: Information about the language pack used.
        language_identification: Language identification results.
    """

    created_at: str
    type: str
    transcription_config: Optional[dict[str, Any]] = None
    orchestrator_version: Optional[str] = None
    translation_errors: Optional[list[dict[str, Any]]] = None
    summarization_errors: Optional[list[dict[str, Any]]] = None
    sentiment_analysis_errors: Optional[list[dict[str, Any]]] = None
    topic_detection_errors: Optional[list[dict[str, Any]]] = None
    auto_chapters_errors: Optional[list[dict[str, Any]]] = None
    alignment_config: Optional[dict[str, Any]] = None
    output_config: Optional[dict[str, Any]] = None
    language_pack_info: Optional[dict[str, Any]] = None
    language_identification: Optional[dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RecognitionMetadata:
        """Create RecognitionMetadata from dictionary."""
        return cls(
            created_at=data["created_at"],
            type=data["type"],
            transcription_config=data.get("transcription_config"),
            orchestrator_version=data.get("orchestrator_version"),
            translation_errors=data.get("translation_errors"),
            summarization_errors=data.get("summarization_errors"),
            sentiment_analysis_errors=data.get("sentiment_analysis_errors"),
            topic_detection_errors=data.get("topic_detection_errors"),
            auto_chapters_errors=data.get("auto_chapters_errors"),
            alignment_config=data.get("alignment_config"),
            output_config=data.get("output_config"),
            language_pack_info=data.get("language_pack_info"),
            language_identification=data.get("language_identification"),
        )


@dataclass
class RecognitionDisplay:
    """Display properties for a recognition alternative."""

    direction: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RecognitionDisplay:
        return cls(direction=data["direction"])


@dataclass
class RecognitionAlternative:
    """List of possible job output item values, ordered by likelihood."""

    content: str
    confidence: float
    language: str
    display: Optional[RecognitionDisplay] = None
    speaker: Optional[str] = None
    tags: Optional[list[str]] = None
    words: Optional[list[dict[str, Any]]] = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RecognitionAlternative:
        """Create RecognitionAlternative from dictionary."""
        return cls(
            content=data["content"],
            confidence=data["confidence"],
            language=data["language"],
            display=RecognitionDisplay.from_dict(data["display"]) if data.get("display") else None,
            speaker=data.get("speaker"),
            tags=data.get("tags"),
            words=data.get("words"),
        )


@dataclass
class WrittenFormRecognitionResult:
    """A WrittenFormRecognitionResult describes a simple object which consists solely of 'word' type entries with a start and end time. It can occur only inside the written_form property of a full RecognitionResult."""

    start_time: float
    end_time: float
    type: str
    alternatives: list[RecognitionAlternative]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WrittenFormRecognitionResult:
        return cls(
            start_time=data["start_time"],
            end_time=data["end_time"],
            type=data["type"],
            alternatives=[RecognitionAlternative.from_dict(a) for a in data["alternatives"]],
        )


@dataclass
class SpokenFormRecognitionResult:
    """A SpokenFormRecognitionResult describes a simple object which consists solely of 'word' or 'punctuation' type entries with a start and end time. It can occur only inside the spoken_form property of a full RecognitionResult."""

    start_time: float
    end_time: float
    type: str
    alternatives: list[RecognitionAlternative]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SpokenFormRecognitionResult:
        return cls(
            start_time=data["start_time"],
            end_time=data["end_time"],
            type=data["type"],
            alternatives=[RecognitionAlternative.from_dict(a) for a in data["alternatives"]],
        )


@dataclass
class RecognitionResult:
    """An ASR job output item. The primary item types are `word` and `punctuation`. Other item types may be present, for example to provide semantic information of different forms.

    For `entity` results, `entity_class` is the class the entity was formatted as, e.g. "date" or "money" with
    smart formatting entities, or the specific Entity Detection class (e.g. "name_given", "dob") with Entity
    Detection or PII Redaction.
    """

    type: str
    start_time: float
    end_time: float
    channel: Optional[str] = None
    volume: Optional[float] = None
    alternatives: Optional[list[RecognitionAlternative]] = None
    is_eos: Optional[bool] = None
    attaches_to: Optional[str] = None
    written_form: Optional[list[WrittenFormRecognitionResult]] = None
    spoken_form: Optional[list[SpokenFormRecognitionResult]] = None
    entity_class: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RecognitionResult:
        """Create RecognitionResult from dictionary."""
        alternatives = (
            [RecognitionAlternative.from_dict(alt) for alt in data["alternatives"]]
            if data.get("alternatives")
            else None
        )

        written_form = (
            [WrittenFormRecognitionResult.from_dict(w) for w in data["written_form"]]
            if data.get("written_form")
            else None
        )
        spoken_form = (
            [SpokenFormRecognitionResult.from_dict(s) for s in data["spoken_form"]] if data.get("spoken_form") else None
        )

        return cls(
            type=data["type"],
            start_time=data["start_time"],
            end_time=data["end_time"],
            channel=data.get("channel"),
            volume=data.get("volume"),
            alternatives=alternatives,
            is_eos=data.get("is_eos"),
            attaches_to=data.get("attaches_to"),
            written_form=written_form,
            spoken_form=spoken_form,
            entity_class=data.get("entity_class"),
        )


@dataclass
class SpeakerIdentifier:
    """A unique speaker detected in the transcript."""

    label: str
    speaker_identifiers: list[str]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SpeakerIdentifier:
        """Create SpeakerIdentifier from dictionary."""
        return cls(
            label=data["label"],
            speaker_identifiers=data["speaker_identifiers"],
        )


@dataclass
class Transcript:
    """
    Complete transcript result from a batch transcription job.

    This class represents the full transcript response including all
    metadata, recognition results, and optional analysis features.

    Attributes:
        format: Speechmatics JSON transcript format version.
        job: Job information and metadata.
        metadata: Recognition process metadata.
        results: List of recognition results with timing and alternatives.
        speakers: List of unique speakers detected in the transcript, each with a label and byte identifiers.
        translations: Optional translations by language code.
        summary: Optional transcript summarization.
        sentiment_analysis: Optional sentiment analysis results.
        topics: Optional topic detection results.
        chapters: Optional auto-generated chapters.
        audio_events: Optional timestamped audio events.
        audio_event_summary: Optional audio event statistics.
    """

    _LANG_PACK_WORD_DELIMITER_KEY = "word_delimiter"
    _LANG_PACK_PER_LANG_DELIMITERS_KEY = "per_language_word_delimiters"

    _UNKNOWN_SPEAKER_LABEL = "UU"

    format: str
    job: JobInfo
    metadata: RecognitionMetadata
    results: list[RecognitionResult]
    speakers: Optional[list[SpeakerIdentifier]] = None
    translations: Optional[dict[str, Any]] = None
    summary: Optional[dict[str, Any]] = None
    sentiment_analysis: Optional[dict[str, Any]] = None
    topics: Optional[dict[str, Any]] = None
    chapters: Optional[list[dict[str, Any]]] = None
    audio_events: Optional[list[dict[str, Any]]] = None
    audio_event_summary: Optional[dict[str, Any]] = None

    @property
    def transcript_text(self) -> str:
        """
        Extract the full transcript text from results with proper formatting.

        This method intelligently processes the transcript results to create
        properly formatted text, handling word delimiters, punctuation, and
        speaker changes based on language and configuration.

        Returns:
            Formatted transcript text with proper spacing and punctuation.
        """
        if not self.results:
            return ""

        # Get language pack info for word delimiter
        default_word_delimiter = " "  # Default
        # Applicable only for the next gen models
        per_lang_word_delimiters: dict = {}
        if self.metadata and self.metadata.language_pack_info:
            if self._LANG_PACK_WORD_DELIMITER_KEY in self.metadata.language_pack_info:
                default_word_delimiter = self.metadata.language_pack_info[self._LANG_PACK_WORD_DELIMITER_KEY]

            if self._LANG_PACK_PER_LANG_DELIMITERS_KEY in self.metadata.language_pack_info:
                per_lang_word_delimiters = self.metadata.language_pack_info[self._LANG_PACK_PER_LANG_DELIMITERS_KEY]

        # Group results by speaker and process
        transcript_parts = []
        current_speaker = None
        # Each entry is (word, delimiter), where delimiter is looked up from per_language_word_delimiters
        # using the word's language code, falling back to the default word delimiter.
        # For example, [("hello", " "), ("world", " ")]
        current_group: list[tuple[str, str]] = []

        for result in self.results:
            if not result.alternatives:
                continue

            alternative = result.alternatives[0]
            content = alternative.content
            # The API returns "UU" when no speaker was identified, which must not
            # be rendered as a speaker label.
            speaker = None if alternative.speaker == self._UNKNOWN_SPEAKER_LABEL else alternative.speaker
            word_delimiter = default_word_delimiter
            if alternative.language and alternative.language in per_lang_word_delimiters:
                word_delimiter = per_lang_word_delimiters[alternative.language]

            # Handle speaker changes
            if speaker != current_speaker:
                # Process accumulated group for previous speaker
                if current_group:
                    text = self._join_content_items(current_group)
                    if current_speaker:
                        transcript_parts.append(f"SPEAKER {current_speaker}: {text}")  # type: ignore[unreachable]
                    else:
                        transcript_parts.append(text)
                    current_group = []

                current_speaker = speaker

            # Add content to current group with its word delimiter
            if content:
                current_group.append((content, word_delimiter))

        # Process final group
        if current_group:
            text = self._join_content_items(current_group)
            if current_speaker:
                transcript_parts.append(f"SPEAKER {current_speaker}: {text}")
            else:
                transcript_parts.append(text)

        return "\n".join(transcript_parts)

    def _join_content_items(self, content_items: list[tuple[str, str]]) -> str:
        """
        Join content items with appropriate spacing and punctuation handling.

        Args:
            content_items: List of (content, word_delimiter) pairs to join.

        Returns:
            Properly formatted text string.
        """
        if not content_items:
            return ""

        result: list[str] = []

        for i, (content, word_delimiter) in enumerate(content_items):
            if not content:
                continue

            # Check if this content is punctuation
            is_punctuation = content.strip() in ".,!?;:()[]{}\"'-"

            # Add delimiter before content unless:
            # - It's the first item
            # - It's punctuation
            # - Previous item ended with whitespace
            if i > 0 and not is_punctuation and result and not result[-1].endswith(" "):
                result.append(word_delimiter)

            result.append(content)

        return "".join(result).strip()

    @property
    def confidence(self) -> Optional[float]:
        """Calculate average confidence from all results."""
        confidences = [result.alternatives[0].confidence for result in self.results if result.alternatives]
        return sum(confidences) / len(confidences) if confidences else None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Transcript:
        """Create Transcript from API response dictionary."""
        job_data = data["job"]
        job_info = JobInfo.from_dict(job_data)

        metadata_data = data["metadata"]
        metadata = RecognitionMetadata.from_dict(metadata_data)

        results = [RecognitionResult.from_dict(result) for result in data["results"]]

        speakers_data = data.get("speakers")
        speakers = [SpeakerIdentifier.from_dict(s) for s in speakers_data] if speakers_data else None

        return cls(
            format=data["format"],
            job=job_info,
            metadata=metadata,
            results=results,
            speakers=speakers,
            translations=data.get("translations"),
            summary=data.get("summary"),
            sentiment_analysis=data.get("sentiment_analysis"),
            topics=data.get("topics"),
            chapters=data.get("chapters"),
            audio_events=data.get("audio_events"),
            audio_event_summary=data.get("audio_event_summary"),
        )


@dataclass
class ConnectionConfig:
    """
    Configuration for HTTP connection parameters.

    This class defines connection-related settings and timeouts.

    Attributes:
        connect_timeout: Timeout in seconds for connection establishment.
        operation_timeout: Default timeout for API operations.
    """

    connect_timeout: float = 30.0
    operation_timeout: float = 300.0
