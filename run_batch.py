
import argparse
import json
import os
import re
import sys
import traceback
from pathlib import Path

import soundfile as sf
from dotenv import load_dotenv

from gnani.stt import GnaniSTTClient
from gnani.tts import GnaniTTSClient

from agent import answer_question_with_evidence


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
SUPPORTED_AUDIO = {".wav", ".mp3", ".flac", ".ogg", ".m4a"}


def safe_name(filename):
    """Create a safe output folder name from an input filename."""
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", Path(filename).stem)


def write_text(path, content):
    path.write_text(content, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Process customer audio files using the ZentroMart voice agent."
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Folder containing customer audio files"
    )
    parser.add_argument(
        "--output",
        default="outputs",
        help="Folder where results will be saved"
    )
    args = parser.parse_args()

    input_dir = Path(args.input).resolve()
    output_dir = Path(args.output).resolve()

    if not input_dir.is_dir():
        raise SystemExit(f"Input folder does not exist: {input_dir}")

    load_dotenv(BASE_DIR / ".env")
    api_key = os.getenv("GNANI_API_KEY")

    if not api_key:
        raise SystemExit(
            "GNANI_API_KEY is missing. Add it to your .env file."
        )

    audio_files = sorted(
        path for path in input_dir.iterdir()
        if path.is_file() and path.suffix.lower() in SUPPORTED_AUDIO
    )

    if not audio_files:
        raise SystemExit(
            f"No supported audio files found in {input_dir}"
        )

    output_dir.mkdir(parents=True, exist_ok=True)

    # Use Gnani for both speech recognition and speech synthesis.
    stt_client = GnaniSTTClient(api_key=api_key)
    tts_client = GnaniTTSClient(api_key=api_key)

    summary_rows = []

    print(f"Found {len(audio_files)} audio file(s).")
    print(f"Output directory: {output_dir}")

    for index, audio_path in enumerate(audio_files, start=1):
        result_dir = output_dir / (
            f"{index:03d}_{safe_name(audio_path.name)}"
        )
        result_dir.mkdir(parents=True, exist_ok=True)

        print(f"\n[{index}/{len(audio_files)}] {audio_path.name}")

        row = {
            "input_file": audio_path.name,
            "status": "failed",
            "transcript": "",
            "reply": "",
            "error": "",
        }

        try:
            # ------------------------------------------
            # A. SPEECH TO TEXT
            # ------------------------------------------
            transcription = stt_client.transcribe(
                str(audio_path),
                language_code="en-IN"
            )

            transcript = transcription.get("transcript", "").strip()
            row["transcript"] = transcript

            write_text(
                result_dir / "transcript.txt",
                transcript
            )

            if not transcript:
                reply = (
                    "Sorry, I couldn't understand the audio. "
                    "Please try recording your question again."
                )

                evidence = []
                status = "unclear_audio"

            else:
                # --------------------------------------
                # B. RETRIEVE ANSWER AND EVIDENCE
                # --------------------------------------
                response = answer_question_with_evidence(transcript)

                reply = response["answer"]
                evidence = response.get("evidence", [])
                status = response.get("status", "unknown")

            row["reply"] = reply
            row["status"] = status

            write_text(result_dir / "reply.txt", reply)

            # ------------------------------------------
            # C. SAVE EXACT RETRIEVED EVIDENCE
            # ------------------------------------------
            evidence_path = result_dir / "evidence.json"

            with evidence_path.open("w", encoding="utf-8") as file:
                json.dump(
                    {
                        "input_file": audio_path.name,
                        "transcript": transcript,
                        "answer_status": status,
                        "evidence": evidence,
                    },
                    file,
                    indent=2,
                    ensure_ascii=False
                )

            # ------------------------------------------
            # D. TEXT TO SPEECH USING GNANI
            # ------------------------------------------
            audio_bytes = tts_client.synthesize(
                reply,
                voice="Kaveri",
                model="timbre-v2.5",
                language="en-IN",
                speed=1.0
            )

            reply_audio_path = result_dir / "reply.wav"
            reply_audio_path.write_bytes(audio_bytes)

            # Validate that the audio can be opened.
            # Do not require a sound device for batch processing.
            audio_data, sample_rate = sf.read(
                str(reply_audio_path),
                frames=1
            )

            print("Transcript:", transcript)
            print("Status:", status)
            print("Reply saved:", result_dir / "reply.txt")
            print("Audio saved:", reply_audio_path)
            print("Evidence saved:", evidence_path)

        except Exception as error:
            row["error"] = f"{type(error).__name__}: {error}"

            write_text(
                result_dir / "error.txt",
                row["error"]
            )

            print("Processing failed:", row["error"])

            # Continue with the remaining audio files.
            # One failed file should not stop the whole batch.

        summary_rows.append(row)

    # ----------------------------------------------
    # E. SAVE SUMMARY
    # ----------------------------------------------
    import csv

    summary_path = output_dir / "summary.csv"

    with summary_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        fieldnames = [
            "input_file",
            "status",
            "transcript",
            "reply",
            "error",
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(summary_rows)

    successful = sum(
        1 for row in summary_rows
        if row["status"] != "failed"
    )

    print("\n" + "=" * 50)
    print("BATCH PROCESSING COMPLETE")
    print(f"Files processed: {len(audio_files)}")
    print(f"Completed: {successful}")
    print(f"Failed: {len(audio_files) - successful}")
    print(f"Summary: {summary_path}")
    print("=" * 50)


if __name__ == "__main__":
    main()
