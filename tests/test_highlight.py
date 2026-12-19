# Standard library imports
import os
from unittest.mock import MagicMock, patch

# Third-party imports
import pytest

# Local package imports
from ai_clips_maker.highlight.pegasus_ranker import PegasusHighlightRanker
from ai_clips_maker.highlight.exceptions import MissingApiKeyError
from ai_clips_maker.txtslice.matcher import MediaSegment


# Fixtures
@pytest.fixture
def candidate_clips():
    return [
        MediaSegment(0.0, 20.0, 0, 100),
        MediaSegment(20.0, 45.0, 100, 250),
        MediaSegment(45.0, 80.0, 250, 400),
    ]


# ----------------------------
# No-network unit tests
# ----------------------------


def test_missing_api_key_raises(monkeypatch):
    """
    Ranker construction without a key (and none in the env) should raise.
    """
    monkeypatch.delenv("TWELVELABS_API_KEY", raising=False)
    with pytest.raises(MissingApiKeyError):
        PegasusHighlightRanker()


def test_parse_score():
    """
    Pegasus replies are free text; the first number is extracted as the score.
    """
    assert PegasusHighlightRanker._parse_score("92") == 92.0
    assert PegasusHighlightRanker._parse_score("Score: 73 out of 100") == 73.0
    assert PegasusHighlightRanker._parse_score("8.5") == 8.5
    assert PegasusHighlightRanker._parse_score("no number here") == 0.0
    assert PegasusHighlightRanker._parse_score("") == 0.0


def test_rank_clips_sorts_descending(candidate_clips):
    """
    rank_clips returns (segment, score) pairs sorted best-first without touching
    the network (the Pegasus call is mocked).
    """
    ranker = PegasusHighlightRanker(api_key="test-key")

    # Map each clip's start time to a fake Pegasus score.
    scores = {0.0: "30", 20.0: "90", 45.0: "60"}

    def fake_analyze(*, start_time, **kwargs):
        resp = MagicMock()
        resp.data = scores[start_time]
        return resp

    with patch.object(ranker._client, "analyze", side_effect=fake_analyze):
        ranked = ranker.rank_clips(
            candidate_clips, video_url="http://example.com/v.mp4"
        )

    assert [score for _, score in ranked] == [90.0, 60.0, 30.0]
    assert ranked[0][0].begin_sec == 20.0


def test_rank_clips_top_k(candidate_clips):
    """
    top_k limits the number of returned clips.
    """
    ranker = PegasusHighlightRanker(api_key="test-key")

    def fake_analyze(*, start_time, **kwargs):
        resp = MagicMock()
        resp.data = str(int(start_time))
        return resp

    with patch.object(ranker._client, "analyze", side_effect=fake_analyze):
        ranked = ranker.rank_clips(
            candidate_clips, video_url="http://example.com/v.mp4", top_k=2
        )

    assert len(ranked) == 2


def test_failed_scoring_is_non_fatal(candidate_clips):
    """
    A clip whose Pegasus call errors scores 0.0 and sinks to the bottom.
    """
    ranker = PegasusHighlightRanker(api_key="test-key")

    def fake_analyze(*, start_time, **kwargs):
        if start_time == 20.0:
            raise RuntimeError("network blip")
        resp = MagicMock()
        resp.data = "50"
        return resp

    with patch.object(ranker._client, "analyze", side_effect=fake_analyze):
        ranked = ranker.rank_clips(
            candidate_clips, video_url="http://example.com/v.mp4"
        )

    assert ranked[-1][1] == 0.0
    assert ranked[-1][0].begin_sec == 20.0


# ----------------------------
# Live test (skipped without an API key)
# ----------------------------


@pytest.mark.skipif(
    not os.environ.get("TWELVELABS_API_KEY"),
    reason="TWELVELABS_API_KEY not set; skipping live Pegasus call",
)
def test_live_pegasus_scoring():
    """
    End-to-end: rank one short window of a public sample video with real Pegasus.
    """
    ranker = PegasusHighlightRanker()
    sample_url = (
        "https://commondatastorage.googleapis.com/gtv-videos-bucket/"
        "sample/ForBiggerBlazes.mp4"
    )
    clips = [MediaSegment(0.0, 8.0, 0, 50)]
    ranked = ranker.rank_clips(clips, video_url=sample_url)

    assert len(ranked) == 1
    assert 0.0 <= ranked[0][1] <= 100.0
