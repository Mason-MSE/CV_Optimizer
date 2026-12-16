import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from fastapi.testclient import TestClient
from main import app
from routers import cv
from services.ai_service import Assessment, Evidence, score_assessment, run_application, Requirements, Draft, Letter
from services.latex_generator import generate_latex
from services.ai_service import layout_preserves_content


class ApplicationTests(unittest.TestCase):
    def test_score_rejects_unverifiable_evidence(self):
        assessment = Assessment(feedback='Review', evidence=[
            Evidence(requirement_index=0, status='met', original_evidence='Python', resume_evidence='Python', gap=''),
            Evidence(requirement_index=1, status='met', original_evidence='AWS', resume_evidence='AWS', gap='')])
        result = score_assessment(assessment, ['Python', 'AWS'], 'Python developer', 'Python and AWS')
        self.assertEqual(result['score'], 50)
        self.assertEqual(result['evidence'][1]['status'], 'missing')

    def test_partial_and_missing_assessment(self):
        row = Evidence(requirement_index=0, status='partial', original_evidence='Python', resume_evidence='Python', gap='More experience needed')
        self.assertEqual(score_assessment(Assessment(feedback='', evidence=[row]), ['Python'], 'Python', 'Python')['score'], 50)
        with self.assertRaises(ValueError):
            score_assessment(Assessment(feedback='', evidence=[]), ['Python'], 'Python', 'Python')

    def test_latex_escapes_untrusted_commands(self):
        result = generate_latex('姓名 A&B 98% $100 _ # {x} ~ ^ \\input{secrets}\n- Python')
        self.assertIn(r'A\&B 98\%', result)
        self.assertNotIn(r'\input{secrets}', result)
        self.assertIn(r'\textbackslash{}input\{secrets\}', result)
        self.assertIn(r'\end{document}', result)

    def test_bounded_optimization_does_not_claim_target(self):
        review = Assessment(feedback='Gap', evidence=[Evidence(requirement_index=0, status='missing', original_evidence='', resume_evidence='', gap='No AWS')])
        responses = [Requirements(requirements=['AWS']), review, Draft(optimized_text='Python developer'), review,
                     Draft(optimized_text='Python developer'), review, Letter(cover_letter='Dear hiring manager'), ValueError('layout fallback')]
        with patch('services.ai_service.genai.Client'), patch('services.ai_service._generate', side_effect=responses):
            result = run_application('Python developer', 'AWS required', 'test-key')
        self.assertEqual(result['attempts'], 2)
        self.assertFalse(result['target_met'])
        self.assertEqual(result['after_match']['score'], 0)

    def test_target_reached_stops_after_first_rewrite(self):
        partial = Assessment(feedback='Improve wording', evidence=[Evidence(requirement_index=0, status='partial', original_evidence='Python', resume_evidence='Python', gap='Make skill explicit')])
        met = Assessment(feedback='Matched', evidence=[Evidence(requirement_index=0, status='met', original_evidence='Python', resume_evidence='Python', gap='')])
        responses = [Requirements(requirements=['Python']), partial, Draft(optimized_text='Python developer'), met, Letter(cover_letter='Dear team'), ValueError('layout fallback')]
        with patch('services.ai_service.genai.Client'), patch('services.ai_service._generate', side_effect=responses):
            result = run_application('Python developer', 'Python required', 'test-key')
        self.assertTrue(result['target_met'])
        self.assertEqual(result['attempts'], 1)
        self.assertEqual(result['after_match']['score'], 100)

    def test_upload_export_download_and_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            uploads = Path(directory) / 'uploads'
            uploads.mkdir()
            with patch.object(cv, 'UPLOAD_DIR', str(uploads)), patch.object(cv, 'OUTPUT_DIR', directory):
                client = TestClient(app)
                self.assertEqual(client.get('/api/health').status_code, 200)
                payload = {'optimized_text': 'Jane Doe\nPython & SQL', 'cover_letter': 'Dear team,\nI use Python.', 'feedback': 'OK'}
                with patch.object(cv, 'run_application', return_value=payload) as mocked:
                    response = client.post('/api/cv/full', files={'file': ('cv.txt', b'Jane Doe Python')}, data={'job_description': 'Python', 'api_key': 'private-key'})
                self.assertEqual(response.status_code, 200, response.text)
                mocked.assert_called_once_with('Jane Doe Python', 'Python', 'private-key', False)
                self.assertNotIn('private-key', response.text)
                self.assertEqual(list(uploads.iterdir()), [])
                for link in response.json()['downloads'].values():
                    self.assertEqual(client.get(link).status_code, 200)
                archive = client.get(response.json()['downloads']['overleaf_zip']).content
                with zipfile.ZipFile(io.BytesIO(archive)) as z:
                    self.assertEqual(set(z.namelist()), {'main.tex', 'cover_letter.tex', 'README.txt'})
                self.assertEqual(client.post('/api/cv/full', files={'file': ('bad.exe', b'x')}).status_code, 400)
                self.assertEqual(client.post('/api/cv/full', files={'file': ('empty.txt', b'')}).status_code, 400)
                self.assertEqual(client.get('/api/cv/download/not-valid/optimized_cv.tex').status_code, 404)

    def test_structured_template_and_content_preservation(self):
        layout = {'name': 'Jane Doe', 'headline': 'Engineer', 'contact_lines': ['Auckland'],
                  'sections': [{'heading': 'Experience', 'paragraphs': [], 'entries': [
                      {'title': 'Example Co', 'subtitle': 'Developer', 'dates': '2026',
                       'location': 'NZ', 'paragraphs': [], 'bullets': ['Built Python tools'],
                       'technologies': 'Python & SQL'}]}]}
        original = 'Jane Doe\nEngineer\nAuckland\nExperience\nExample Co Developer 2026 NZ\n- Built Python tools\nPython & SQL'
        self.assertTrue(layout_preserves_content(layout, original))
        self.assertFalse(layout_preserves_content(layout, original.replace('Python', 'Java')))
        from services.ai_service import normalize_layout
        normalized = normalize_layout({'name': 'Jane Doe', 'headline': '', 'contact_lines': [], 'sections': []}, original)
        self.assertNotIn('AWS certified', str(normalized))
        normalized = normalize_layout({'name': 'Jane Doe', 'headline': '', 'contact_lines': [], 'sections': []}, original + '\nAWS certified')
        self.assertIn('AWS certified', str(normalized))
        latex = generate_latex(original, resume=layout)
        self.assertIn(r'\documentclass[10pt,a4paper]{article}', latex)
        self.assertIn(r'\definecolor{navy}{HTML}{172B4D}', latex)
        self.assertIn(r'\role{Example Co}{Developer}{2026}{NZ}', latex)
        self.assertIn(r'\tech{Python \& SQL}', latex)
        self.assertIn(r'\begin{itemize}', latex)
        self.assertTrue(latex.endswith('\\end{document}\n'))

    def test_sdk_client_configuration(self):
        from google import genai
        with genai.Client(api_key="test-only", http_options={"timeout": 120000}) as client:
            self.assertIsNotNone(client.models)

    def test_no_key_does_not_prevent_startup(self):
        with patch.dict(os.environ, {'GOOGLE_API_KEY': ''}):
            with self.assertRaises(ValueError):
                run_application('Python')


if __name__ == '__main__':
    unittest.main()
