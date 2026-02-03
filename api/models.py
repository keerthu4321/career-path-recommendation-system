from django.db import models
from django.contrib.auth.models import User

class Assessment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assessments')
    tenth_percentage = models.FloatField()
    twelfth_percentage = models.FloatField()
    stream = models.CharField(max_length=50)
    logical_reasoning = models.IntegerField()
    coding_skills = models.IntegerField()
    communication_skills = models.IntegerField()
    creative_writing = models.IntegerField()
    
    # Flexible storage for interests and extra data
    interests = models.JSONField(default=list)
    work_environment = models.CharField(max_length=100)
    career_goals = models.TextField()
    
    # Results
    prediction = models.CharField(max_length=100)
    confidence = models.FloatField()
    all_match_scores = models.JSONField(default=dict)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.prediction} ({self.created_at.date()})"

class DatasetRecord(models.Model):
    tenth_percentage = models.FloatField()
    twelfth_percentage = models.FloatField()
    stream = models.CharField(max_length=50)
    logical_reasoning = models.IntegerField()
    coding_skills = models.IntegerField()
    communication_skills = models.IntegerField()
    creative_writing = models.IntegerField()
    career_path = models.CharField(max_length=100)
    
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Record: {self.career_path}"

class UserOTP(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='otp')
    otp_hash = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now=True)

    def is_valid(self):
        from django.utils import timezone
        import datetime
        # 10 minutes expiry
        return self.created_at >= timezone.now() - datetime.timedelta(minutes=10)

    def __str__(self):
        return f"OTP for {self.user.username}"
