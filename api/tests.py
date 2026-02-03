from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth.models import User
from .prediction_service import PredictionService
from unittest.mock import patch, MagicMock
import datetime

class AuthAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.register_url = '/api/auth/register/'
        self.login_url = '/api/auth/login/'

    def test_user_registration(self):
        data = {
            "username": "testuser",
            "password": "StrongPassword123",
            "email": "test@example.com",
            "first_name": "Test",
            "last_name": "User",
            "confirm_password": "StrongPassword123"
        }
        response = self.client.post(self.register_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)

    def test_user_login(self):
        User.objects.create_user(username='loginuser', password='password123')
        data = {"username": "loginuser", "password": "password123"}
        response = self.client.post(self.login_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

class MLPredictionTests(TestCase):
    def test_prediction_logic(self):
        sample_data = {
            'tenth_percentage': 90,
            'twelfth_percentage': 92,
            'stream': 'science',
            'logical_reasoning': 10,
            'coding_skills': 10,
            'communication_skills': 5,
            'creative_writing': 3
        }
        result = PredictionService.predict(sample_data)
        self.assertEqual(result['prediction'], 'Software Engineer')

class AssessmentAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='student', password='password123')
        self.client.force_authenticate(user=self.user)
        self.assessment_url = '/api/assessment/'

    @patch('api.serializers.get_assessments_collection')
    def test_assessment_submission(self, mock_get_collection):
        mock_collection = MagicMock()
        mock_collection.insert_one.return_value.inserted_id = 'mock_id'
        mock_get_collection.return_value = mock_collection

        data = {
            "tenth_percentage": 85,
            "twelfth_percentage": 88,
            "stream": "science",
            "logical_reasoning": 8,
            "coding_skills": 9,
            "communication_skills": 7,
            "creative_writing": 4,
            "interests": ["Coding"],
            "work_environment": "remote",
            "career_goals": "lead dev"
        }
        response = self.client.post(self.assessment_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(mock_collection.insert_one.called)

class ReportAndResourcesTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='report_user', password='password123')
        self.client.force_authenticate(user=self.user)

    @patch('api.views.get_assessments_collection')
    def test_pdf_download_success(self, mock_get_collection):
        mock_collection = MagicMock()
        mock_collection.find_one.return_value = {
            'user_id': self.user.id,
            'prediction': 'Software Engineer',
            'confidence': 0.92,
            'tenth_percentage': 90,
            'twelfth_percentage': 90,
            'logical_reasoning': 9,
            'coding_skills': 9,
            'communication_skills': 8,
            'created_at': datetime.datetime.now()
        }
        mock_get_collection.return_value = mock_collection

        response = self.client.get('/api/career/report/pdf/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # FileResponse might not have Content-Type in test context immediately or it might be set
        self.assertTrue(response.has_header('Content-Disposition'))

    @patch('api.views.get_assessments_collection')
    def test_career_resources_success(self, mock_get_collection):
        mock_collection = MagicMock()
        mock_collection.find_one.return_value = {
            'prediction': 'Software Engineer'
        }
        mock_get_collection.return_value = mock_collection

        response = self.client.get('/api/career/resources/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('resources', response.data)
        self.assertEqual(response.data['domain'], 'Software Engineer')

class AdminAccessTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='student_user', password='password123')
        self.admin = User.objects.create_superuser(username='admin_user', password='password123', email='admin@test.com')

    def test_admin_stats_restricted(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/admin/stats/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    @patch('api.admin_service.get_assessments_collection')
    @patch('api.admin_service.User.objects.count')
    def test_admin_stats_allowed(self, mock_user_count, mock_get_collection):
        mock_user_count.return_value = 1
        mock_collection = MagicMock()
        mock_collection.find.return_value = []
        mock_get_collection.return_value = mock_collection

        self.client.force_authenticate(user=self.admin)
        response = self.client.get('/api/admin/stats/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

class ResourceRobustnessTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='robust_user', password='password123')
        self.client.force_authenticate(user=self.user)

    def test_youtube_thumbnail_utility(self):
        from .utils import get_youtube_thumbnail
        url = "https://www.youtube.com/watch?v=szX-Y77_sEc"
        thumb = get_youtube_thumbnail(url)
        self.assertEqual(thumb, "https://img.youtube.com/vi/szX-Y77_sEc/0.jpg")
        
        url_with_ref = "https://www.youtube.com/watch?v=szX-Y77_sEc&feature=related"
        thumb_ref = get_youtube_thumbnail(url_with_ref)
        self.assertEqual(thumb_ref, "https://img.youtube.com/vi/szX-Y77_sEc/0.jpg")

    def test_case_insensitive_resources(self):
        # Test with lowercase
        response = self.client.get('/api/career/resources/software engineer/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['domain'], 'Software Engineer')
        
        # Test with messy casing and spaces
        response = self.client.get('/api/career/resources/%20sOfTwArE%20EnGiNeEr%20/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['domain'], 'Software Engineer')

    def test_case_insensitive_roadmap_pdf(self):
        response = self.client.get('/api/career/roadmap/pdf/data scientist/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.has_header('Content-Disposition'))
        self.assertIn('Data_Scientist_Roadmap.pdf', response['Content-Disposition'])
