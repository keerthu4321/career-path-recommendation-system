from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import RegisterView, UserProfileView, AssessmentView, AdminStatsView, AdminUserListView, AdminPredictionsView, DatasetUploadView, DownloadReportPDFView, CareerResourcesView, RetrainModelView, DownloadRoadmapPDFView, CheckCredentialsView, VerifyOTPView

urlpatterns = [
    # Auth
    path('auth/register/', RegisterView.as_view(), name='auth_register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/login/step1/', CheckCredentialsView.as_view(), name='login_step1'),
    path('auth/login/step2/', VerifyOTPView.as_view(), name='login_step2'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # User
    path('user/profile/', UserProfileView.as_view(), name='user_profile'),
    
    # Assessment
    path('assessment/', AssessmentView.as_view(), name='assessment'),

    # Admin
    path('admin/stats/', AdminStatsView.as_view(), name='admin_stats'),
    path('admin/users/', AdminUserListView.as_view(), name='admin_users'),
    path('admin/predictions/', AdminPredictionsView.as_view(), name='admin_predictions'),
    path('admin/upload-dataset/', DatasetUploadView.as_view(), name='admin_upload_dataset'),
    path('admin/retrain/', RetrainModelView.as_view(), name='admin_retrain'),
    
    # Reports & Resources
    path('career/report/pdf/', DownloadReportPDFView.as_view(), name='download_report_pdf'),
    path('career/resources/', CareerResourcesView.as_view(), name='career_resources'),
    path('career/resources/<str:domain>/', CareerResourcesView.as_view(), name='career_resources_domain'),
    path('career/roadmap/pdf/<str:domain>/', DownloadRoadmapPDFView.as_view(), name='download_roadmap_pdf'),
]
