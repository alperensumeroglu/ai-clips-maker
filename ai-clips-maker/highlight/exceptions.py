"""
Custom exception types for Pegasus-based highlight ranking.
These keep error handling consistent with the rest of the pipeline.
"""


class HighlightRankingError(Exception):
    """
    Base exception for all errors raised while ranking highlights.
    """

    pass


class TwelveLabsNotInstalledError(HighlightRankingError):
    """
    Raised when the optional `twelvelabs` SDK is required but not installed.
    """

    pass


class MissingApiKeyError(HighlightRankingError):
    """
    Raised when no TwelveLabs API key is provided or found in the environment.
    """

    pass
