"""Validation and local caching for lockscreen text and image content."""

import hashlib
import ipaddress
import os
import socket
import tempfile
import urllib.parse
import urllib.request


DEFAULT_LOCKSCREEN_TEXT = (
    "ФОКУС ПОКУС\n\n"
    "КОМПЬЮТЕР В БЛОКУС\n\n"
    "ВЫ УСТАНОВИЛИ МАЙНЕР\n\n"
    "КОМПЬЮТЕР ДОБЫВАЕТ НАМ $$$"
)
LOCKSCREEN_TEXT_MAX_LENGTH = 500
LOCKSCREEN_IMAGE_MAX_BYTES = 5 * 1024 * 1024
LOCKSCREEN_IMAGE_MAX_PIXELS = 16_000_000
_ALLOWED_IMAGE_FORMATS = {"bmp", "gif", "jpeg", "jpg", "png", "webp"}


def validate_lockscreen_text(text: str) -> str:
    if not isinstance(text, str):
        raise ValueError("Текст экрана блокировки должен быть строкой")
    text = text.strip()
    if not text:
        raise ValueError("Введите текст экрана блокировки")
    if len(text) > LOCKSCREEN_TEXT_MAX_LENGTH:
        raise ValueError(
            f"Текст экрана блокировки не должен превышать "
            f"{LOCKSCREEN_TEXT_MAX_LENGTH} символов"
        )
    return text


def validate_image_url(url: str) -> str:
    if not isinstance(url, str):
        raise ValueError("Ссылка на изображение должна быть строкой")
    url = url.strip()
    if not url:
        return ""
    if len(url) > 2048 or any(character.isspace() for character in url):
        raise ValueError("Некорректная ссылка на изображение")

    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme.lower() != "https" or not parsed.hostname:
        raise ValueError("Для изображения укажите HTTPS-ссылку")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("Ссылка с логином или паролем не поддерживается")
    try:
        port = parsed.port
    except ValueError as exc:
        raise ValueError("Некорректный порт в ссылке") from exc
    if port not in (None, 443):
        raise ValueError("Разрешены только HTTPS-ссылки на стандартном порту")
    if parsed.fragment:
        raise ValueError("Ссылка на изображение не должна содержать фрагмент")
    return url


def _validate_public_image_url(url: str) -> None:
    hostname = urllib.parse.urlsplit(url).hostname
    if not hostname:
        raise ValueError("Некорректная ссылка на изображение")
    _validate_public_host(hostname)


def _validate_public_host(host: str) -> None:
    try:
        addresses = {ipaddress.ip_address(host)}
    except ValueError:
        if host.lower() == "localhost" or "." not in host:
            raise ValueError("Разрешены только публичные интернет-адреса")
        try:
            records = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        except OSError as exc:
            raise ValueError("Не удалось определить адрес сервера изображения") from exc
        addresses = {
            ipaddress.ip_address(record[4][0])
            for record in records
        }

    if not addresses or any(not address.is_global for address in addresses):
        raise ValueError("Ссылка должна вести на публичный интернет-адрес")


class _PublicHttpsRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urllib.parse.urljoin(req.full_url, newurl)
        target = validate_image_url(target)
        _validate_public_image_url(target)
        return super().redirect_request(req, fp, code, msg, headers, target)


def _validate_image_data(data: bytes) -> str:
    from PyQt5.QtCore import QByteArray, QBuffer, QIODevice
    from PyQt5.QtGui import QImageReader

    buffer = QBuffer()
    buffer.setData(QByteArray(data))
    if not buffer.open(QIODevice.ReadOnly):
        raise ValueError("Не удалось прочитать изображение")

    reader = QImageReader(buffer)
    reader.setDecideFormatFromContent(True)
    if not reader.canRead():
        raise ValueError("Ссылка не содержит поддерживаемое изображение")

    image_format = bytes(reader.format()).decode("ascii", "ignore").lower()
    if image_format not in _ALLOWED_IMAGE_FORMATS:
        raise ValueError("Поддерживаются только растровые изображения")

    size = reader.size()
    width, height = size.width(), size.height()
    if (
        width <= 0
        or height <= 0
        or width > 8192
        or height > 8192
        or width * height > LOCKSCREEN_IMAGE_MAX_PIXELS
    ):
        raise ValueError("Слишком большой размер изображения")

    image = reader.read()
    if image.isNull():
        raise ValueError("Не удалось декодировать изображение")
    return image_format


def download_lockscreen_image(url: str, storage_dir: str) -> str:
    url = validate_image_url(url)
    if not url:
        return ""
    _validate_public_image_url(url)

    opener = urllib.request.build_opener(_PublicHttpsRedirectHandler())
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "AntiGameController lockscreen"},
    )
    with opener.open(request, timeout=12) as response:
        final_url = validate_image_url(response.geturl())
        _validate_public_image_url(final_url)
        content_type = response.headers.get("Content-Type", "")
        content_type = content_type.split(";", 1)[0].strip().lower()
        if content_type and (
            not content_type.startswith("image/")
            or content_type == "image/svg+xml"
        ):
            raise ValueError("Сервер ссылки не вернул растровое изображение")

        content_length = response.headers.get("Content-Length")
        if content_length:
            try:
                content_length_bytes = int(content_length)
            except ValueError as exc:
                raise ValueError("Некорректный размер изображения") from exc
            if content_length_bytes > LOCKSCREEN_IMAGE_MAX_BYTES:
                raise ValueError("Изображение превышает лимит 5 МБ")
        data = response.read(LOCKSCREEN_IMAGE_MAX_BYTES + 1)

    if len(data) > LOCKSCREEN_IMAGE_MAX_BYTES:
        raise ValueError("Изображение превышает лимит 5 МБ")
    image_format = _validate_image_data(data)

    os.makedirs(storage_dir, exist_ok=True)
    digest = hashlib.sha256(data).hexdigest()
    extension = "jpg" if image_format == "jpeg" else image_format
    target_path = os.path.join(storage_dir, f"{digest}.{extension}")
    if os.path.exists(target_path):
        return target_path

    file_descriptor, temporary_path = tempfile.mkstemp(
        prefix=".lockscreen-", dir=storage_dir
    )
    try:
        with os.fdopen(file_descriptor, "wb") as image_file:
            image_file.write(data)
        os.replace(temporary_path, target_path)
    finally:
        if os.path.exists(temporary_path):
            os.remove(temporary_path)
    return target_path
