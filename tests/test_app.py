from itertools import product

from django.template import Context, Template
from django.test import SimpleTestCase

from the_face_report import (
    DATASET_METADATA,
    SHAPE_ORDER,
    all_shapes,
    classify_answers,
    classify_key,
    get_dataset_summary,
    get_questions,
    get_shape,
    get_shape_stats,
    get_symmetry_bands,
)


class DatasetAndClassifierTests(SimpleTestCase):
    def test_six_shapes_complete_and_valid(self):
        shapes = all_shapes()
        self.assertEqual(len(shapes), 6)
        self.assertEqual(tuple(s.shape for s in shapes), SHAPE_ORDER)
        for shape in shapes:
            self.assertTrue(shape.eyewear["best"])
            self.assertTrue(shape.hairstyles["women"])
            self.assertTrue(shape.hairstyles["men"])
            self.assertTrue(shape.beards["best"])
            self.assertEqual(
                shape.guides["eyewear"],
                f"https://thefacereport.com/guides/glasses-for-{shape.shape}-face",
            )
        self.assertIsNone(get_shape("nonexistent"))

    def test_all_81_classifier_paths_resolve(self):
        self.assertEqual(len(get_questions()), 4)
        seen_primary = set()
        count = 0
        for fl, fh, jw, jl in product((0, 1, 2), repeat=4):
            res = classify_answers(fl, fh, jw, jl)
            key_res = classify_key(f"{fl}{fh}{jw}{jl}")
            self.assertEqual(res.key, key_res.key)
            self.assertEqual(res.primary.shape, key_res.primary.shape)
            self.assertIn(res.primary.shape, SHAPE_ORDER)
            if res.secondary is not None:
                self.assertIn(res.secondary.shape, SHAPE_ORDER)
            seen_primary.add(res.primary.shape)
            count += 1
        self.assertEqual(count, 81)
        self.assertEqual(seen_primary, set(SHAPE_ORDER))

    def test_classifier_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            classify_answers(3, 1, 1, 1)
        with self.assertRaises(ValueError):
            classify_answers(-1, 0, 0, 0)
        with self.assertRaises(ValueError):
            classify_answers(True, 0, 0, 0)
        with self.assertRaises(ValueError):
            classify_key("1234")
        with self.assertRaises(ValueError):
            classify_key("111")

    def test_dataset_totals_and_monthly_sums(self):
        shape_stats = get_shape_stats()
        self.assertEqual(len(shape_stats), 6)
        self.assertEqual(sum(r["analyses"] for r in shape_stats), 2048842)
        for row in shape_stats:
            monthly_total = (
                row["analyses_august"]
                + row["analyses_september"]
                + row["analyses_october"]
            )
            self.assertEqual(monthly_total, row["analyses"])

        sym_bands = get_symmetry_bands()
        self.assertEqual(len(sym_bands), 7)
        self.assertEqual(sum(r["analyses"] for r in sym_bands), 2015960)
        self.assertEqual(DATASET_METADATA["doi"], "10.5281/zenodo.24868025")
        self.assertEqual(get_dataset_summary()["total_analyses"], 2048842)


class ViewAndTemplateTagTests(SimpleTestCase):
    def test_style_finder_html_widget_view(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Face Shape Style Finder")
        self.assertContains(resp, "How long is the face compared with its width")

        matched = self.client.get("/?face_length=1&forehead=2&jaw_width=2&jawline=1")
        self.assertEqual(matched.status_code, 200)
        self.assertContains(matched, "Suggested Shape: Heart")

    def test_shapes_list_html_and_json(self):
        resp_html = self.client.get("/shapes/")
        self.assertEqual(resp_html.status_code, 200)
        self.assertContains(resp_html, "Diamond")

        resp_json = self.client.get("/shapes/?format=json")
        self.assertEqual(resp_json.status_code, 200)
        payload = resp_json.json()
        self.assertEqual(payload["count"], 6)
        self.assertEqual([s["shape"] for s in payload["shapes"]], list(SHAPE_ORDER))

    def test_shape_detail_valid_and_404(self):
        resp_html = self.client.get("/shapes/oval/")
        self.assertEqual(resp_html.status_code, 200)
        self.assertContains(resp_html, "Oval Face Shape Style Guide")

        resp_json = self.client.get("/shapes/diamond/?format=json")
        self.assertEqual(resp_json.status_code, 200)
        self.assertEqual(resp_json.json()["label"], "Diamond")
        self.assertEqual(resp_json.json()["share"]["analyses"], 110929)

        missing_html = self.client.get("/shapes/unknown-shape/")
        self.assertEqual(missing_html.status_code, 404)

        missing_json = self.client.get("/shapes/unknown-shape/?format=json")
        self.assertEqual(missing_json.status_code, 404)
        self.assertEqual(missing_json.json()["error"], "shape_not_found")

    def test_classify_json_endpoint(self):
        resp = self.client.get("/classify/?face_length=0&forehead=2&jaw_width=0&jawline=2")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["key"], "0202")
        self.assertEqual(data["primary"]["shape"], "square")

        key_resp = self.client.get("/classify/?key=2100")
        self.assertEqual(key_resp.status_code, 200)
        self.assertEqual(key_resp.json()["primary"]["shape"], "oblong")

        missing = self.client.get("/classify/")
        self.assertEqual(missing.status_code, 400)

        invalid = self.client.get("/classify/?key=9999")
        self.assertEqual(invalid.status_code, 400)

    def test_stats_html_and_json_endpoint(self):
        resp_html = self.client.get("/stats/")
        self.assertEqual(resp_html.status_code, 200)
        self.assertContains(resp_html, "2048842")
        self.assertContains(resp_html, "10.5281/zenodo.24868025")

        resp_json = self.client.get("/stats/?format=json")
        self.assertEqual(resp_json.status_code, 200)
        payload = resp_json.json()
        self.assertEqual(payload["total_analyses"], 2048842)
        self.assertEqual(payload["total_symmetry_analyses"], 2015960)
        self.assertEqual(len(payload["shapes"]), 6)
        self.assertEqual(len(payload["symmetry_bands"]), 7)

    def test_template_tags_render_cleanly(self):
        tpl = Template(
            "{% load the_face_report %}"
            "{% tfr_style_finder '1110' %}"
            "{% tfr_shape_guide 'oval' %}"
            "{% tfr_shape_stats %}"
        )
        rendered = tpl.render(Context({}))
        self.assertIn("tfr-style-finder", rendered)
        self.assertIn("Suggested Shape: Oval", rendered)
        self.assertIn("Oval Face Shape Style Guide", rendered)
        self.assertIn("https://thefacereport.com/guides/glasses-for-oval-face", rendered)
        self.assertIn("tfr-shape-stats", rendered)
        self.assertIn("10.5281/zenodo.24868025", rendered)

        missing_tpl = Template("{% load the_face_report %}{% tfr_shape_guide 'bogus' %}")
        self.assertIn("Unknown face shape", missing_tpl.render(Context({})))
