"""Unit & live pricing verification tests for the zero-dependency videotoken SDK."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from videotoken import VideoTokenClient, VideoTokenError


class TestVideoTokenClient(unittest.TestCase):
    def test_live_pricing_and_estimates(self) -> None:
        client = VideoTokenClient()
        models = client.get_live_pricing()
        self.assertGreaterEqual(len(models), 6)
        names = {m.get("model_name") for m in models}
        self.assertIn("seedance-2-5", names)
        self.assertIn("wan3.0-video", names)

        wan_est = client.estimate_cost("wan3.0-video", resolution="720p", duration=5)
        self.assertGreater(wan_est["rate_per_sec"], 0)
        self.assertAlmostEqual(wan_est["estimated_usd"], round(wan_est["rate_per_sec"] * 5, 4))

        sd_est = client.estimate_cost("seedance-2-5", resolution="720p", duration=5)
        self.assertGreater(sd_est["rate_per_sec"], 0)

    def test_rejects_base64_media_urls(self) -> None:
        client = VideoTokenClient(api_key="vt_test")
        with self.assertRaises(ValueError):
            client.edit_or_extend_seedance(
                prompt="Edit @视频1",
                reference_video_url="data:video/mp4;base64,AAAA",
                task_type="edit",
            )

    def test_generate_seedance_and_wan3_payloads(self) -> None:
        captured = []

        def fake_req(method, path, body=None, auth=True, idempotency_key=None):
            captured.append((method, path, body, auth, idempotency_key))
            if path == "/v1/videos/generations":
                return {"task_id": "tsk_123", "status": "pending"}
            if path == "/v1/videos":
                return {"id": "vid_456", "status": "queued"}
            if path == "/v1/tasks/tsk_123":
                return {"task_id": "tsk_123", "status": "succeeded", "video_url": "https://cdn.example.com/a.mp4"}
            return {}

        client = VideoTokenClient(api_key="vt_test")
        with patch.object(client, "_request", side_effect=fake_req):
            j1 = client.generate_seedance("Hero shot", resolution="480p", draft=True, image_urls=["https://cdn.example.com/ref.png"])
            self.assertEqual(j1["task_id"], "tsk_123")
            done = client.wait_for_task("tsk_123", protocol="generations", poll_interval=0.01)
            self.assertEqual(done["status"], "succeeded")

            j2 = client.generate_wan3("Ramen slow-mo", resolution="720p", ratio="9:16", duration=5)
            self.assertEqual(j2["id"], "vid_456")

        self.assertEqual(captured[0][1], "/v1/videos/generations")
        self.assertTrue(captured[0][2]["draft"])
        self.assertTrue(captured[0][4])  # Idempotency-Key auto-generated
        self.assertEqual(captured[2][1], "/v1/videos")
        self.assertEqual(captured[2][2]["model"], "wan3.0-video")

    def test_missing_api_key_raises(self) -> None:
        client = VideoTokenClient(api_key="")
        with self.assertRaises(VideoTokenError):
            client.generate_wan3("Test prompt")


if __name__ == "__main__":
    unittest.main()
