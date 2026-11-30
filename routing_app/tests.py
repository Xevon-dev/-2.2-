import base64
import zlib
from datetime import date
from urllib.parse import urlencode

from django.test import SimpleTestCase


class GreetingViewsTests(SimpleTestCase):
    def test_path_greeting_calculates_age(self):
        birth_year = date.today().year - 21
        response = self.client.get(f"/hello/Олена/{birth_year}/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode(), "Hello Олена! Тобі 21 років.")

    def test_hello2_uses_query_parameters_and_defaults(self):
        response = self.client.get("/hello2/?name=Іван&year=2000")
        self.assertEqual(response.content.decode(), f"Hello Іван! Тобі {date.today().year - 2000} років.")

        default_response = self.client.get("/hello2/")
        self.assertEqual(default_response.status_code, 200)
        self.assertEqual(default_response.content.decode(), "Hello Світ! Тобі 18 років.")

    def test_greeting_rejects_bad_year_and_empty_name(self):
        for url in ("/hello2/?year=майбутнє", f"/hello2/?year={date.today().year + 1}"):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 400)
        self.assertEqual(self.client.get("/hello2/?name=%20").status_code, 400)
        self.assertEqual(self.client.get("/hello/Іван/not-a-year/").status_code, 404)

    def test_hello3_accepts_form_and_json_post_bodies(self):
        form_response = self.client.post(
            "/hello3/",
            data=urlencode({"name": "Марія", "year": "2000"}),
            content_type="application/x-www-form-urlencoded",
        )
        self.assertEqual(form_response.status_code, 200)
        self.assertIn("Hello Марія!", form_response.content.decode())

        json_response = self.client.post(
            "/hello3/",
            data='{"name":"Тарас","year":2000}',
            content_type="application/json",
        )
        self.assertEqual(json_response.status_code, 200)
        self.assertIn("Hello Тарас!", json_response.content.decode())

    def test_hello3_rejects_invalid_body_and_year(self):
        invalid_json = self.client.post("/hello3/", data="{", content_type="application/json")
        invalid_year = self.client.post("/hello3/", {"year": "невідомо"})
        self.assertEqual(invalid_json.status_code, 400)
        self.assertEqual(invalid_year.status_code, 400)


class CompressionViewsTests(SimpleTestCase):
    def test_compression_round_trip(self):
        original = "Стиснення працює: український текст!"
        response = self.client.get("/comp/", {"text": original})

        self.assertEqual(response.status_code, 200)
        token = response.json()["data"]
        self.assertEqual(
            zlib.decompress(base64.urlsafe_b64decode(token)).decode("utf-8"),
            original,
        )
        decompressed = self.client.get("/decomp/", {"data": token})
        self.assertEqual(decompressed.status_code, 200)
        self.assertEqual(decompressed.json(), {"text": original})

    def test_compression_endpoints_report_invalid_input(self):
        self.assertEqual(self.client.get("/comp/").status_code, 400)
        self.assertEqual(self.client.get("/decomp/", {"data": "not-valid"}).status_code, 400)

    def test_decompression_rejects_oversized_output(self):
        payload = base64.urlsafe_b64encode(zlib.compress(b"x" * 1_000_001)).decode("ascii")
        response = self.client.get("/decomp/", {"data": payload})
        self.assertEqual(response.status_code, 413)
