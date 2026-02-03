from django.contrib.auth.models import User
from .models import Assessment
from collections import Counter

class AdminDashboardService:
    @classmethod
    def get_aggregate_stats(cls):
        # 1. Django User Stats
        total_users = User.objects.count()
        
        # 2. Django Assessment Stats (was MongoDB)
        total_assessments = Assessment.objects.count()
        
        # 3. Top Career Predictions
        predictions = Assessment.objects.values_list('prediction', flat=True)
        career_counts = Counter(predictions)
        top_careers = sorted(career_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            'total_users': total_users,
            'total_assessments': total_assessments,
            'top_careers': top_careers,
            'active_since': '2026-01-01' # Fixed for simulation
        }

    @classmethod
    def get_user_list(cls):
        users = User.objects.all().values('id', 'username', 'email', 'date_joined', 'is_staff')
        return list(users)

    @classmethod
    def get_all_predictions(cls):
        # Find latest 50 predictions (was MongoDB)
        predictions = Assessment.objects.all().order_by('-created_at').values()[:50]
        return list(predictions)
