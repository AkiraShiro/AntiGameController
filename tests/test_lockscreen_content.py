import os
import socket
import tempfile
import unittest
from unittest.mock import Mock, patch

from PyQt5.QtCore import QBuffer, QIODevice
from PyQt5.QtGui import QImage

import lockscreen_content


class FakeImageResponse:
    def __init__(self, data, url, content_type="image/png"):
        self.data = data
        self.url = url
        self.headers = {
            "Content-Type": content_type,
            "Content-Length": str(len(data)),
        }

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def geturl(self):
        return self.url

    def read(self, size):
        return self.data[:size]


class LockscreenContentTests(unittest.TestCase):
    @staticmethod
    def make_png():
        image = QImage(2, 2, QImage.Format_RGB32)
        image.fill(0xFF4488CC)
        buffer = QBuffer()
        if not buffer.open(QIODevice.WriteOnly):
            raise RuntimeError("Could not open image buffer")
        if not image.save(buffer, "PNG"):
            raise RuntimeError("Could not encode test image")
        return bytes(buffer.data())

    def test_image_url_requires_https_and_public_host(self):
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            lockscreen_content.validate_image_url("http://example.org/image.png")
        with self.assertRaisesRegex(ValueError, "логином"):
            lockscreen_content.validate_image_url(
                "https://user:password@example.org/image.png"
            )

        with patch(
            "lockscreen_content.socket.getaddrinfo",
            return_value=[
                (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 443))
            ],
        ):
            with self.assertRaisesRegex(ValueError, "публичный"):
                lockscreen_content._validate_public_host("images.example.org")

    def test_download_saves_only_validated_raster_image_locally(self):
        image_data = self.make_png()
        response = FakeImageResponse(
            image_data,
            "https://images.example.org/image.png",
        )
        opener = Mock()
        opener.open.return_value = response

        with tempfile.TemporaryDirectory() as temp_dir, patch(
            "lockscreen_content._validate_public_host"
        ), patch(
            "lockscreen_content.urllib.request.build_opener",
            return_value=opener,
        ):
            image_path = lockscreen_content.download_lockscreen_image(
                "https://images.example.org/image.png", temp_dir
            )

            self.assertTrue(os.path.isfile(image_path))
            with open(image_path, "rb") as saved_image:
                self.assertEqual(saved_image.read(), image_data)
            opener.open.assert_called_once()

    def test_download_rejects_non_image_response(self):
        response = FakeImageResponse(
            b"<html>not an image</html>",
            "https://images.example.org/image.png",
            content_type="text/html",
        )
        opener = Mock()
        opener.open.return_value = response

        with tempfile.TemporaryDirectory() as temp_dir, patch(
            "lockscreen_content._validate_public_host"
        ), patch(
            "lockscreen_content.urllib.request.build_opener",
            return_value=opener,
        ):
            with self.assertRaisesRegex(ValueError, "растровое"):
                lockscreen_content.download_lockscreen_image(
                    "https://images.example.org/image.png", temp_dir
                )
            self.assertEqual(os.listdir(temp_dir), [])


if __name__ == "__main__":
    unittest.main()
