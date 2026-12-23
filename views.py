from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from .models import StudentProfile, SkillRecord, ProjectEvidence, ActionRoadmap, InterviewSession
from .ai_engine import generate_roadmap, evaluate_interview


def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            StudentProfile.objects.create(
                user=user,
                branch=request.POST.get("branch", "MCA"),
                cgpa=float(request.POST.get("cgpa") or 7.5),
                target_role=request.POST.get("target_role", "Frontend Web Developer"),
            )
            login(request, user)
            return redirect("home")
    else:
        form = UserCreationForm()
    return render(request, "dashboard/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("home")
    else:
        form = AuthenticationForm()
    return render(request, "dashboard/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("login")


@login_required(login_url="login")
def home(request):
    # Fetch or create profile for the currently logged-in user
    profile, _ = StudentProfile.objects.get_or_create(
        user=request.user,
        defaults={"branch": "MCA", "cgpa": 7.5, "target_role": "Frontend Web Developer"},
    )

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "update_profile":
            profile.branch = request.POST.get("branch", profile.branch)
            profile.cgpa = float(request.POST.get("cgpa", profile.cgpa) or 0.0)
            profile.target_role = request.POST.get("target_role", profile.target_role)
            profile.save()

        elif action == "add_skill":
            SkillRecord.objects.create(
                student=profile,
                skill_name=request.POST.get("skill_name"),
                proficiency_score=int(request.POST.get("proficiency_score", 70)),
                evidence_type=request.POST.get("evidence_type", "Self-Assessment"),
            )

        elif action == "add_project":
            ProjectEvidence.objects.create(
                student=profile,
                title=request.POST.get("title"),
                description=request.POST.get("description"),
                tech_stack=request.POST.get("tech_stack"),
                github_url=request.POST.get("github_url", ""),
            )

        elif action == "generate_roadmap":
            skills_list = [f"{s.skill_name} ({s.proficiency_score}%)" for s in profile.skills.all()]
            projects_list = [f"{p.title} [{p.tech_stack}]" for p in profile.projects.all()]
            ai_result = generate_roadmap(profile.target_role, profile.cgpa, skills_list, projects_list)
            ActionRoadmap.objects.create(
                student=profile,
                gap_summary=ai_result.gap_summary,
                priority_skills=ai_result.priority_skills,
                weekly_action_plan=ai_result.weekly_action_plan,
                recommended_project=ai_result.recommended_project,
            )

        elif action == "submit_interview":
            question = request.POST.get("question")
            answer = request.POST.get("user_answer")
            eval_result = evaluate_interview(profile.target_role, question, answer)
            InterviewSession.objects.create(
                student=profile,
                role=profile.target_role,
                question=question,
                user_answer=answer,
                ai_feedback=eval_result.feedback,
                score=eval_result.score,
            )
        return redirect("home")

    skills = profile.skills.all()
    projects = profile.projects.all()
    latest_roadmap = profile.roadmaps.order_by("-created_at").first()
    interviews = profile.interviews.order_by("-created_at")

    # Compute overall readiness score across academics, skills, projects, and interviews
    avg_skill = sum(s.proficiency_score for s in skills) / skills.count() if skills.exists() else 0
    avg_interview = sum(i.score for i in interviews) / interviews.count() if interviews.exists() else 0
    project_bonus = min(projects.count() * 10, 25)
    cgpa_score = min((profile.cgpa / 10.0) * 25, 25)
    readiness_score = round(min((avg_skill * 0.35) + (avg_interview * 0.15) + project_bonus + cgpa_score, 100))

    context = {
        "profile": profile,
        "skills": skills,
        "projects": projects,
        "roadmap": latest_roadmap,
        "interviews": interviews,
        "readiness_score": readiness_score,
        "avg_interview": round(avg_interview),
    }
    return render(request, "dashboard/index.html", context)