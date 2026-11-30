import base64
import binascii
import json
import zlib
from datetime import date

from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt


MAX_TEXT_BYTES = 1_000_000
DEFAULT_NAME = "Світ"


def _greeting(name, year):
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Параметр name не може бути порожнім.")
    if year < 1 or year > date.today().year:
        raise ValueError("Параметр year має бути роком не пізніше поточного.")
    age = date.today().year - year
    return f"Hello {clean_name}! Тобі {age} років."


def _greeting_response(name, year):
    try:
        return HttpResponse(_greeting(name, year), content_type="text/plain; charset=utf-8")
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)


def hello(request: HttpRequest, name: str, year: int) -> HttpResponse:
    if request.method != "GET":
        return HttpResponse(status=405)
    return _greeting_response(name, year)


def hello2(request: HttpRequest) -> HttpResponse:
    if request.method != "GET":
        return HttpResponse(status=405)
    name = request.GET.get("name", DEFAULT_NAME)
    year_value = request.GET.get("year", str(date.today().year - 18))
    try:
        year = int(year_value)
    except (TypeError, ValueError):
        return JsonResponse({"error": "Параметр year має бути цілим числом."}, status=400)
    return _greeting_response(name, year)


@csrf_exempt
def hello3(request: HttpRequest) -> HttpResponse:
    if request.method != "POST":
        return HttpResponse(status=405)

    content_type = request.headers.get("Content-Type", "").split(";", 1)[0].strip()
    if content_type == "application/json":
        try:
            data = json.loads(request.body)
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({"error": "Тіло запиту має містити коректний JSON."}, status=400)
        if not isinstance(data, dict):
            return JsonResponse({"error": "JSON має бути об'єктом із name та year."}, status=400)
        name = data.get("name", DEFAULT_NAME)
        year_value = data.get("year", date.today().year - 18)
    else:
        name = request.POST.get("name", DEFAULT_NAME)
        year_value = request.POST.get("year", date.today().year - 18)

    try:
        year = int(year_value)
    except (TypeError, ValueError):
        return JsonResponse({"error": "Параметр year має бути цілим числом."}, status=400)
    return _greeting_response(str(name), year)


def comp(request: HttpRequest) -> HttpResponse:
    if request.method != "GET":
        return HttpResponse(status=405)
    text = request.GET.get("text")
    if text is None:
        return JsonResponse({"error": "Передайте текст у параметрі text."}, status=400)
    encoded_text = text.encode("utf-8")
    if len(encoded_text) > MAX_TEXT_BYTES:
        return JsonResponse({"error": "Текст перевищує дозволений розмір."}, status=413)

    compressed = zlib.compress(encoded_text)
    token = base64.urlsafe_b64encode(compressed).decode("ascii")
    return JsonResponse({"text": text, "data": token})


def decomp(request: HttpRequest) -> HttpResponse:
    if request.method != "GET":
        return HttpResponse(status=405)
    token = request.GET.get("data")
    if token is None:
        return JsonResponse({"error": "Передайте стиснені дані у параметрі data."}, status=400)
    try:
        compressed = base64.b64decode(token.encode("ascii"), altchars=b"-_", validate=True)
        decompressor = zlib.decompressobj()
        decoded = decompressor.decompress(compressed, MAX_TEXT_BYTES + 1)
        if len(decoded) > MAX_TEXT_BYTES or decompressor.unconsumed_tail:
            return JsonResponse({"error": "Розпакований текст перевищує дозволений розмір."}, status=413)
        decoded += decompressor.flush(MAX_TEXT_BYTES + 1 - len(decoded))
        if len(decoded) > MAX_TEXT_BYTES:
            return JsonResponse({"error": "Розпакований текст перевищує дозволений розмір."}, status=413)
        if not decompressor.eof:
            raise zlib.error("Incomplete compressed stream")
        text = decoded.decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError, binascii.Error, zlib.error, ValueError):
        return JsonResponse({"error": "Параметр data не містить коректних стиснених даних."}, status=400)
    return JsonResponse({"text": text})
