"""Regression tests for channel cover image URL support."""

import unittest

from catwiz.links import is_channel_url, is_valid_yt_url


class ChannelUrlTests(unittest.TestCase):
    def test_supported_channel_url_shapes(self):
        urls = (
            "https://www.youtube.com/@CatWiz",
            "https://youtube.com/@CatWiz/videos",
            "https://www.youtube.com/channel/UC123456",
            "https://youtube.com/c/CatWiz",
            "https://youtube.com/user/CatWiz",
        )
        for url in urls:
            with self.subTest(url=url):
                self.assertTrue(is_channel_url(url))
                self.assertTrue(is_valid_yt_url(url))

    def test_video_and_playlist_urls_are_not_channel_urls(self):
        self.assertFalse(is_channel_url("https://www.youtube.com/watch?v=abc"))
        self.assertFalse(is_channel_url("https://www.youtube.com/playlist?list=abc"))
        self.assertTrue(is_valid_yt_url("https://www.youtube.com/watch?v=abc"))

    def test_non_youtube_urls_are_rejected(self):
        self.assertFalse(is_valid_yt_url("https://example.com/@CatWiz"))
        self.assertFalse(is_channel_url("https://example.com/@CatWiz"))


if __name__ == "__main__":
    unittest.main()
