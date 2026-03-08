
import unittest
import os
import sys
import pandas as pd
from io import BytesIO

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app import app

class TestFormats(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True
        
        self.data = pd.DataFrame({
            'packet_size': [100],
            'duration': [0.1],
            'src_bytes': [100],
            'dst_bytes': [50],
            'flag': [1]
        })

    def test_json_upload(self):
        json_content = self.data.to_json(orient='records')
        response = self.app.post('/predict', data={
            'file': (BytesIO(json_content.encode('utf-8')), 'test.json')
        })
        self.assertEqual(response.status_code, 200)
        print("JSON Upload Verified")

    def test_excel_upload(self):
        # Requires openpyxl
        excel_buffer = BytesIO()
        self.data.to_excel(excel_buffer, index=False)
        excel_buffer.seek(0)
        
        response = self.app.post('/predict', data={
            'file': (excel_buffer, 'test.xlsx')
        })
        self.assertEqual(response.status_code, 200)
        print("Excel Upload Verified")

if __name__ == '__main__':
    unittest.main()
