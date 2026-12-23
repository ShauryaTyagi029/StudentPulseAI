from django.contrib import admin
from .models import StudentProfile, SkillRecord, ProjectEvidence, ActionRoadmap, InterviewSession

admin.site.register(StudentProfile)
admin.site.register(SkillRecord)
admin.site.register(ProjectEvidence)
admin.site.register(ActionRoadmap)
admin.site.register(InterviewSession)