"""
Example showing Entity Detection and PII Redaction with the batch Client.

Two jobs are run on the same audio:

1. Entity Detection: entities such as names, dates of birth and credit card
   numbers are detected and returned as ``entity`` results, each with its
   specific ``entity_class`` (e.g. "name_given", "dob").
2. PII Redaction: entities in the chosen classes are replaced throughout the
   transcript with a label based on their class (e.g. "[name_given]").

``RedactionConfig.entity_classes`` takes ``RedactionEntityClass`` values, plain
strings, or a mix of both. Groups (e.g. ``PII``, ``PCI``, ``GDPR``) and specific
entity types (e.g. ``CREDIT_CARD``) can be combined.
"""

import os

from speechmatics.batch import Client
from speechmatics.batch import EntitiesConfig
from speechmatics.batch import JobConfig
from speechmatics.batch import JobType
from speechmatics.batch import RedactionConfig
from speechmatics.batch import RedactionEntityClass
from speechmatics.batch import Transcript
from speechmatics.batch import TranscriptionConfig

audio_file = os.getenv("AUDIO_FILE_PATH", os.path.join(os.path.dirname(__file__), "../example1.wav"))


def detect_entities(client: Client) -> None:
    """Detect entities and list each one with its entity class."""
    print("\n1) Entity Detection")

    config = JobConfig(
        type=JobType.TRANSCRIPTION,
        transcription_config=TranscriptionConfig(
            language="en",
            enable_entities=True,
            entities_config=EntitiesConfig(detect_advanced_entities=True),
        ),
    )

    result = client.transcribe(audio_file, config=config, timeout=None)
    assert isinstance(result, Transcript)

    print(f"   Transcript: {result.transcript_text}")

    entities = [r for r in result.results if r.type == "entity"]
    if not entities:
        print("   No entities detected.")
    for entity in entities:
        content = entity.alternatives[0].content if entity.alternatives else ""
        print(f"   [{entity.start_time:.2f}s] {entity.entity_class}: {content}")


def redact_pii(client: Client) -> None:
    """Redact personal and payment card information from the transcript."""
    print("\n2) PII Redaction")

    config = JobConfig(
        type=JobType.TRANSCRIPTION,
        transcription_config=TranscriptionConfig(
            language="en",
            enable_redaction=True,
            redaction_config=RedactionConfig(
                entity_classes=[RedactionEntityClass.PII, RedactionEntityClass.PCI],
            ),
        ),
    )

    result = client.transcribe(audio_file, config=config, timeout=None)
    assert isinstance(result, Transcript)

    print(f"   Redacted transcript: {result.transcript_text}")


def main() -> None:
    """Run the Entity Detection and PII Redaction examples."""
    with Client(api_key=os.getenv("SPEECHMATICS_API_KEY")) as client:
        try:
            detect_entities(client)
            redact_pii(client)

        except FileNotFoundError:
            print(f"Audio file not found: {audio_file}")
            print("Set AUDIO_FILE_PATH environment variable to specify audio file")

        except Exception as e:
            print(f"Transcription failed: {e}")


if __name__ == "__main__":
    main()
