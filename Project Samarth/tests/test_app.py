import unittest
import json
from app import app


class FlaskAppTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.client.testing = True

    def test_home_page(self):
        res = self.client.get('/')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Project Samarth', res.data)

    def test_highest_rainfall_query(self):
        res = self.client.post('/ask', json={'question': 'Which district had the highest rainfall?'})
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertIn('Highest annual rainfall', data['answer'])

    def test_top_n_lowest_with_chart(self):
        res = self.client.post('/ask', json={'question': 'lowest 3 districts by rainfall'})
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertIn('Lowest 3 districts', data['answer'])
        self.assertIsInstance(data.get('chart'), dict)
        self.assertEqual(len(data['chart'].get('labels', [])), 3)

    def test_empty_message(self):
        res = self.client.post('/ask', json={'question': ''})
        self.assertEqual(res.status_code, 400)


if __name__ == '__main__':
    unittest.main()