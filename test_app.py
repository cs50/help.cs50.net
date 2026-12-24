import os
import unittest
from unittest.mock import patch

from app import app


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    @patch("model.mark_reviewed")
    def test_review_requires_login(self, mark):
        response = self.client.post("/review", data={"1": "true"})
        self.assertEqual(response.status_code, 403)
        mark.assert_not_called()

    @patch.dict(os.environ, HELP50_PASSWORD="example")
    @patch("model.unreviewed_matchless")
    @patch("model.mark_reviewed")
    def test_review_pages_and_logout(self, mark, unreviewed):
        query = unreviewed.return_value
        query.paginate.return_value.items = []
        query.paginate.return_value.pages = 2
        response = self.client.post("/review", data={"password": "example"})
        self.assertIn(b"1 of 2", response.data)
        response = self.client.get("/review?page=2")
        self.assertIn(b"2 of 2", response.data)
        query.paginate.assert_called_with(page=2, per_page=25, error_out=False)
        response = self.client.post("/review", data={"1": "true"})
        mark.assert_called_once_with("1")
        self.assertIn(b"1 of 2", response.data)
        self.assertEqual(self.client.get("/logout").status_code, 302)
        self.assertIn(b"Password", self.client.get("/review").data)
