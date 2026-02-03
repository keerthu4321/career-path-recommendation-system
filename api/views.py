from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import UserSerializer, AssessmentSerializer
from .models import Assessment, DatasetRecord
from django.contrib.auth import authenticate
from .prediction_service import PredictionService
from .admin_service import AdminDashboardService
import datetime
import pandas as pd
import io
from django.http import FileResponse
from .utils import generate_career_pdf, generate_roadmap_pdf
from .constants import DOMAIN_RESOURCES
from ml_engine.train_model import train

class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': serializer.data,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserProfileView(APIView):
    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

class AssessmentView(APIView):
    def post(self, request):
        serializer = AssessmentSerializer(data=request.data)
        if serializer.is_valid():
            # 1. Trigger ML Prediction
            try:
                prediction_result = PredictionService.predict(serializer.validated_data)
            except Exception as e:
                return Response({'error': f'ML Prediction failed: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            assessment = serializer.save(
                user=request.user,
                prediction=prediction_result['prediction'],
                confidence=prediction_result['confidence'],
                all_match_scores=prediction_result['all_probabilities']
            )
            
            return Response({
                'message': 'Assessment processed successfully',
                'assessment_id': assessment.id,
                'prediction': prediction_result['prediction'],
                'confidence': prediction_result['confidence']
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        assessments = Assessment.objects.filter(user=request.user).order_by('-created_at')
        serializer = AssessmentSerializer(assessments, many=True)
        return Response(serializer.data)

class AdminStatsView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        stats = AdminDashboardService.get_aggregate_stats()
        return Response(stats)

class AdminUserListView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        users = AdminDashboardService.get_user_list()
        return Response(users)

class AdminPredictionsView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        predictions = AdminDashboardService.get_all_predictions()
        return Response(predictions)

class DatasetUploadView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request):
        if 'file' not in request.FILES:
            return Response({'error': 'No file uploaded'}, status=status.HTTP_400_BAD_REQUEST)
        
        file = request.FILES['file']
        try:
            df = pd.read_csv(io.StringIO(file.read().decode('utf-8')))
            required = ['tenth_percentage', 'twelfth_percentage', 'stream', 'coding_skills', 'career_path']
            if not all(col in df.columns for col in required):
                 return Response({'error': f'Missing columns. Required: {required}'}, status=status.HTTP_400_BAD_REQUEST)
            
            records = [DatasetRecord(**item) for item in df.to_dict('records')]
            DatasetRecord.objects.bulk_create(records)
            
            return Response({'message': f'Successfully uploaded {len(records)} records.'})
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class DownloadReportPDFView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # 1. Fetch latest assessment for the current user from MySQL
        latest_assessment = Assessment.objects.filter(user=request.user).order_by('-created_at').first()

        if not latest_assessment:
            return Response({'error': 'No assessment found for this user.'}, status=status.HTTP_404_NOT_FOUND)

        # 2. Get user data from Django ORM
        user_data = {
            'username': request.user.username,
            'email': request.user.email,
            'first_name': request.user.first_name,
            'last_name': request.user.last_name
        }

        # 3. Generate PDF
        try:
            pdf_buffer = generate_career_pdf(user_data, latest_assessment)
            return FileResponse(pdf_buffer, as_attachment=True, filename='Career_Report.pdf')
        except Exception as e:
            return Response({'error': f'PDF Generation failed: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class CareerResourcesView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, domain=None):
        # 1. If domain is not provided in URL, try to get it from latest assessment
        if not domain:
            latest = Assessment.objects.filter(user=request.user).order_by('-created_at').first()
            if latest:
                domain = latest.prediction
        
        # 2. Fallback to a default if still no domain found
        if not domain:
            domain = 'Software Engineer' # Default fallback
            
        # 3. Fetch resources from constants (Case-insensitive)
        domain_normalized = domain.strip().lower()
        resources = None
        
        for key in DOMAIN_RESOURCES.keys():
            if key.strip().lower() == domain_normalized:
                resources = DOMAIN_RESOURCES[key]
                domain = key # Keep original casing for display
                break
        
        if resources is None:
            resources = DOMAIN_RESOURCES.get('Software Engineer', [])
            domain = 'Software Engineer'
            
        # 4. Enhance resources with thumbnails if missing
        from .utils import get_youtube_thumbnail
        enhanced_resources = []
        for res in resources:
            r = res.copy()
            if not r.get('thumbnail') and r.get('url'):
                r['thumbnail'] = get_youtube_thumbnail(r['url'])
            enhanced_resources.append(r)
        
        return Response({
            'domain': domain,
            'resources': enhanced_resources
        })

class RetrainModelView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request):
        try:
            # 1. Trigger training
            accuracy = train()
            
            # 2. Force PredictionService to reload the new model
            PredictionService.reload_model()
            
            return Response({
                'message': 'Model retrained successfully',
                'accuracy': f"{accuracy * 100:.2f}%"
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': f'Retraining failed: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class DownloadRoadmapPDFView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, domain):
        # 1. Fetch resources from constants (Case-insensitive)
        domain_normalized = domain.strip().lower()
        resources = None
        
        for key in DOMAIN_RESOURCES.keys():
            if key.strip().lower() == domain_normalized:
                resources = DOMAIN_RESOURCES[key]
                domain = key
                break
        
        if resources is None:
            resources = DOMAIN_RESOURCES.get('Software Engineer', [])
            domain = 'Software Engineer'
            
        # 2. Generate PDF
        try:
            pdf_buffer = generate_roadmap_pdf(domain, resources)
            filename = f"{domain.replace(' ', '_')}_Roadmap.pdf"
            return FileResponse(pdf_buffer, as_attachment=True, filename=filename)
        except Exception as e:
            return Response({'error': f'Roadmap Generation failed: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class CheckCredentialsView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        user = authenticate(username=username, password=password)
        if user is None:
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        
        # Generate OTP
        import random
        import hashlib
        from django.core.mail import send_mail
        from .models import UserOTP
        
        otp = str(random.randint(100000, 999999))
        otp_hash = hashlib.sha256(otp.encode()).hexdigest()
        
        UserOTP.objects.update_or_create(
            user=user,
            defaults={'otp_hash': otp_hash}
        )
        
        # Send Email (Sync for simplicity/reliability in demo)
        try:
            send_mail(
                'Your CareerPath Login OTP',
                f'Your OTP is: {otp}. It is valid for 10 minutes.',
                'noreply@careerpath.com',
                [user.email],
                fail_silently=False,
            )
        except Exception as e:
            # Fallback for demo if email fails (print to console)
            print(f"DEMO OTP for {user.username}: {otp}")
        
        return Response({
            'message': 'Credentials valid. OTP sent to email.',
            'step': 'OTP_REQUIRED',
            'email': user.email
        })

class VerifyOTPView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        otp = request.data.get('otp')
        
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
            
        try:
            user_otp = user.otp
            if not user_otp.is_valid():
                return Response({'error': 'OTP expired'}, status=status.HTTP_400_BAD_REQUEST)
                
            import hashlib
            input_hash = hashlib.sha256(otp.encode()).hexdigest()
            
            if input_hash == user_otp.otp_hash:
                # Success! Generate Token
                refresh = RefreshToken.for_user(user)
                
                # Invalidate OTP to prevent replay
                user_otp.delete()
                
                return Response({
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                })
            else:
                return Response({'error': 'Invalid OTP'}, status=status.HTTP_400_BAD_REQUEST)
                
        except UserOTP.DoesNotExist:
             return Response({'error': 'No OTP request found'}, status=status.HTTP_400_BAD_REQUEST)
