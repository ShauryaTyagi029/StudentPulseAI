from django.db import models
from django.contrib.auth.models import User

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100, default="Student")
    branch = models.CharField(max_length=100, default="MCA")
    cgpa = models.FloatField(default=7.5)
    target_role = models.CharField(max_length=100, default="Frontend Web Developer")

    def __str__(self):
        return f"{self.user.username if self.user else self.name} - {self.target_role}"
class SkillRecord(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="skills")
    skill_name = models.CharField(max_length=100)
    proficiency_score = models.IntegerField(default=50)  # 0 to 100
    evidence_type = models.CharField(max_length=50, default="Self-Assessment")

    def __str__(self):
        return f"{self.skill_name} ({self.proficiency_score}%)"

class ProjectEvidence(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="projects")
    title = models.CharField(max_length=150)
    description = models.TextField()
    tech_stack = models.CharField(max_length=200)
    github_url = models.URLField(blank=True)

    def __str__(self):
        return self.title

class ActionRoadmap(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="roadmaps")
    gap_summary = models.TextField()
    priority_skills = models.JSONField(default=list)
    weekly_action_plan = models.JSONField(default=list)
    recommended_project = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

class InterviewSession(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="interviews")
    role = models.CharField(max_length=100)
    question = models.TextField()
    user_answer = models.TextField()
    ai_feedback = models.TextField()
    score = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)