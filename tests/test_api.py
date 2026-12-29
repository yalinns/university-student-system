import unittest

from api import create_app

NEW = {"student_no": "20260003", "first_name": "Ada", "last_name": "Kaya",
       "email": "ada@uni.edu", "enrollment_year": 2026}


class ApiTest(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    def test_gui_is_served(self):
        with self.client.get("/") as response:
            self.assertEqual(response.status_code, 200)

    def test_get(self):
        self.assertEqual(len(self.client.get("/students").json), 2)
        self.assertEqual(self.client.get("/students/20260001").json["first_name"], "Can")
        self.assertEqual(self.client.get("/students/999").status_code, 404)

    def test_post(self):
        self.assertEqual(self.client.post("/students", json=NEW).status_code, 201)
        self.assertEqual(self.client.get("/students/20260003").json["last_name"], "Kaya")
        self.assertEqual(self.client.post("/students", json=NEW).status_code, 409)

    def test_post_invalid(self):
        for change in ({"first_name": " "}, {"email": "ada"}, {"student_no": "a/b"},
                       {"enrollment_year": "2026"}):
            self.assertEqual(self.client.post("/students", json={**NEW, **change}).status_code, 400)
        self.assertEqual(self.client.post("/students", data="hello").status_code, 400)

    def test_put(self):
        response = self.client.put("/students/20260001", json={**NEW, "first_name": "Cem"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["first_name"], "Cem")
        self.assertEqual(response.json["student_no"], "20260001")
        self.assertEqual(self.client.put("/students/20260001", json={}).status_code, 400)
        self.assertEqual(self.client.put("/students/999", json=NEW).status_code, 404)

    def test_delete(self):
        self.assertEqual(self.client.delete("/students/20260001").status_code, 204)
        self.assertEqual(self.client.get("/students/20260001").status_code, 404)
        self.assertEqual(self.client.delete("/students/20260001").status_code, 404)


if __name__ == "__main__":
    unittest.main()
