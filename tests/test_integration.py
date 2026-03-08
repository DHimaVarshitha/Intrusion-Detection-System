
import unittest
import os
import sys
import pandas as pd
from io import BytesIO

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app

class TestIDS(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True
        
        # Create a dummy CSV file
        self.dummy_data = pd.DataFrame({
            'packet_size': [500, 100, 1500],
            'duration': [0.5, 0.1, 0.05],
            'src_bytes': [200, 100, 100],
            'dst_bytes': [200, 50, 0],
            'flag': [0, 1, 1]
        })
        self.csv_content = self.dummy_data.to_csv(index=False).encode('utf-8')

    def test_homepage(self):
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'DeepGuard IDS', response.data)

    def test_prediction(self):
        response = self.app.post('/predict', data={
            'file': (BytesIO(self.csv_content), 'test.csv')
        })
        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        
        self.assertIn('attack_type', json_data)
        self.assertIn('confidence', json_data)
        self.assertIn('severity', json_data)
        self.assertIn('precautions', json_data)
        
        print(f"\nTest Result: {json_data}")

    def test_no_file(self):
        response = self.app.post('/predict', data={})
        self.assertEqual(response.status_code, 400)

if __name__ == '__main__':
    unittest.main()
