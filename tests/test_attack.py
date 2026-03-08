
import unittest
import os
import sys
import pandas as pd
from io import BytesIO

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app import app

class TestAttack(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True
        
        # Create DoS-like data
        # packet_size ~100, duration ~0.1
        self.data = pd.DataFrame({
            'packet_size': [100, 100, 100, 100],
            'duration': [0.1, 0.1, 0.1, 0.1],
            'src_bytes': [100, 100, 100, 100],
            'dst_bytes': [50, 50, 50, 50],
            'flag': [1, 1, 1, 1]
        })
        self.csv_content = self.data.to_csv(index=False).encode('utf-8')

    def test_alert_generation(self):
        response = self.app.post('/predict', data={
            'file': (BytesIO(self.csv_content), 'attack_test.csv')
        })
        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        print(f"\nAttack Test Result: {json_data}")
        
        # Check if alerts.log exists and contains the filename
        self.assertTrue(os.path.exists('alerts.log'))
        with open('alerts.log', 'r') as f:
            content = f.read()
            self.assertIn('attack_test.csv', content)

if __name__ == '__main__':
    unittest.main()
