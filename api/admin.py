from django.contrib import admin
from .models import Assessment, DatasetRecord, UserOTP

@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'prediction', 'confidence', 'stream', 'created_at')
    list_filter = ('stream', 'prediction', 'created_at')
    search_fields = ('user__username', 'prediction')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
    
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Academic Details', {
            'fields': ('tenth_percentage', 'twelfth_percentage', 'stream')
        }),
        ('Skills Assessment', {
            'fields': ('logical_reasoning', 'coding_skills', 'communication_skills', 'creative_writing')
        }),
        ('Preferences', {
            'fields': ('interests', 'work_environment', 'career_goals')
        }),
        ('Results', {
            'fields': ('prediction', 'confidence', 'all_match_scores', 'created_at')
        }),
    )

@admin.register(DatasetRecord)
class DatasetRecordAdmin(admin.ModelAdmin):
    list_display = ('career_path', 'stream', 'tenth_percentage', 'twelfth_percentage', 'uploaded_at')
    list_filter = ('career_path', 'stream', 'uploaded_at')
    search_fields = ('career_path',)
    readonly_fields = ('uploaded_at',)
    ordering = ('-uploaded_at',)

@admin.register(UserOTP)
class UserOTPAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'is_valid')
    list_filter = ('created_at',)
    search_fields = ('user__username',)
    readonly_fields = ('created_at', 'otp_hash')
    ordering = ('-created_at',)
    
    def is_valid(self, obj):
        return obj.is_valid()
    is_valid.boolean = True
    is_valid.short_description = 'Valid OTP'
