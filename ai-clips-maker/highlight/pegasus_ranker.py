"""
Pegasus-powered highlight ranking for viral clip selection.

`ClipFinder` proposes many candidate segments from a transcript, but it cannot
*watch* the video — it only reasons over text. `PegasusHighlightRanker` adds an
optional second pass that uses TwelveLabs' Pegasus video-understanding model to
score each candidate segment on how likely it is to perform as a short-form
clip, then returns the segments ranked best-first.

This is an opt-in layer: it never runs unless you construct the ranker and call
it explicitly, and it does not change `ClipFinder` behaviour.

Notes
-----
- Requires the optional `twelvelabs` SDK: `pip install twelvelabs`.
- Get a free API key at https://twelvelabs.io (generous free tier).
- Pegasus docs: https://docs.twelvelabs.io
"""

import logging
import os
import re

from .exceptions import (
    HighlightRankingError,
    MissingApiKeyError,
    TwelveLabsNotInstalledError,
)
from ai_clips_maker.txtslice.matcher import MediaSegment

DEFAULT_MODEL = "pegasus1.5"
DEFAULT_PROMPT = (
    "You are selecting moments for a viral short-form video (TikTok, Reels, "
    "Shorts). Watch this segment and rate how likely it is to grab attention "
    "and be shared, on a scale from 0 to 100. Consider hook strength, emotional "
    "punch, clarity, and stand-alone watchability. Respond with only the integer "
    "score."
)


class PegasusHighlightRanker:
    """
    Ranks candidate `MediaSegment`s by viral potential using TwelveLabs Pegasus.
    """

    def __init__(
        self,
        api_key: str = None,
        model_name: str = DEFAULT_MODEL,
        prompt: str = DEFAULT_PROMPT,
        max_tokens: int = 16,
    ) -> None:
        """
        Initialize the ranker.

        Parameters
        ----------
        api_key: str
            TwelveLabs API key. Falls back to the TWELVELABS_API_KEY environment
            variable when omitted.
        model_name: str
            Pegasus model to use (e.g. "pegasus1.5").
        prompt: str
            Prompt sent to Pegasus for each segment. Must ask for an integer score.
        max_tokens: int
            Maximum tokens Pegasus may return per segment.
        """
        # Imported lazily so the SDK is only required when this feature is used.
        try:
            from twelvelabs import TwelveLabs
        except ImportError as exc:
            raise TwelveLabsNotInstalledError(
                "The 'twelvelabs' package is required for Pegasus highlight "
                "ranking. Install it with: pip install twelvelabs"
            ) from exc

        api_key = api_key or os.environ.get("TWELVELABS_API_KEY")
        if not api_key:
            raise MissingApiKeyError(
                "No TwelveLabs API key provided. Pass api_key= or set the "
                "TWELVELABS_API_KEY environment variable. Get a free key at "
                "https://twelvelabs.io"
            )

        self._client = TwelveLabs(api_key=api_key)
        self._model_name = model_name
        self._prompt = prompt
        self._max_tokens = max_tokens

    def rank_clips(
        self,
        clips: list[MediaSegment],
        video_url: str,
        top_k: int = None,
    ) -> list[tuple[MediaSegment, float]]:
        """
        Score each candidate clip with Pegasus and return them ranked best-first.

        Parameters
        ----------
        clips: list[MediaSegment]
            Candidate segments, e.g. the output of `ClipFinder.find_clips`.
        video_url: str
            Publicly reachable URL of the full source video. Pegasus analyses the
            time window of each clip server-side via start/end times.
        top_k: int
            If given, return only the top_k highest-scoring clips.

        Returns
        -------
        list[tuple[MediaSegment, float]]
            (segment, score) pairs sorted by score descending. Scores are in the
            0-100 range produced by the prompt; segments that fail to score are
            assigned 0.0 and kept at the bottom rather than dropped.
        """
        if not isinstance(video_url, str) or not video_url:
            raise HighlightRankingError("video_url must be a non-empty string")

        scored: list[tuple[MediaSegment, float]] = []
        for clip in clips:
            score = self._score_segment(video_url, clip.begin_sec, clip.finish_sec)
            scored.append((clip, score))

        scored.sort(key=lambda pair: pair[1], reverse=True)
        return scored[:top_k] if top_k is not None else scored

    def _score_segment(self, video_url: str, start: float, end: float) -> float:
        """
        Run Pegasus over a single [start, end] window and parse a numeric score.
        Returns 0.0 if the call fails or no number can be parsed.
        """
        from twelvelabs.types.video_context import VideoContext_Url

        try:
            response = self._client.analyze(
                model_name=self._model_name,
                video=VideoContext_Url(url=video_url),
                prompt=self._prompt,
                start_time=float(start),
                end_time=float(end),
                max_tokens=self._max_tokens,
            )
        except Exception as exc:  # noqa: BLE001 - network/SDK errors are non-fatal here
            logging.warning("Pegasus scoring failed for [%s, %s]: %s", start, end, exc)
            return 0.0

        return self._parse_score(response.data)

    @staticmethod
    def _parse_score(text: str) -> float:
        """
        Extract the first number from Pegasus' response text.
        """
        if not text:
            return 0.0
        match = re.search(r"-?\d+(?:\.\d+)?", text)
        return float(match.group()) if match else 0.0
