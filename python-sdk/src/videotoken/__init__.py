"""Zero-dependency Python SDK for VideoToken (https://video-token.cc)."""

from .client import VideoTokenClient, VideoTokenError

__all__ = ["VideoTokenClient", "VideoTokenError"]
__version__ = "0.1.0"
