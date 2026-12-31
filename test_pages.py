import io
import unittest
import numpy as np
from PIL import Image
from app import app
from fixtures import demo, sample
from inspect_pages import analyze, render


class Checks(unittest.TestCase):
    def test_pdf_order(self):
        self.assertEqual([analyze(p)["label"] for p in render(demo())],
                         ["Content","Blank candidate","Review","Review","Review","Blank candidate"])

    def test_dark(self):
        self.assertEqual(analyze(np.zeros((90,90,3),dtype=np.uint8))["label"], "Review")

    def test_edge(self):
        self.assertEqual(analyze(sample("edge",102))["label"], "Review")

    def test_noisy_blank(self):
        self.assertEqual(analyze(sample("speckle",101))["label"], "Blank candidate")

    def test_color(self):
        self.assertGreater(analyze(sample("stamp",101))["components"],0)

    def test_corrupt(self):
        for data in [b"oops",b"%PDF-broken"]:
            response = app.test_client().post("/",data={"scan":(io.BytesIO(data),"scan.pdf")})
            self.assertEqual(response.status_code,400)

    def test_page_limit(self):
        page = Image.new("RGB",(80,100),"white")
        buf = io.BytesIO()
        page.save(buf,"PDF",save_all=True,append_images=[page]*24)
        with self.assertRaises(ValueError):
            next(render(buf.getvalue()))

    def test_no_cache(self):
        self.assertEqual(app.test_client().get("/sample.pdf").headers["Cache-Control"],"no-store")
