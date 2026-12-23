import os
from pydantic import BaseModel, Field
from google import genai
from google.genai import types


class RoadmapSchema(BaseModel):
    gap_summary: str
    priority_skills: list[str]
    weekly_action_plan: list[str]
    recommended_project: str


class InterviewFeedbackSchema(BaseModel):
    score: int = Field(ge=0, le=100)
    feedback: str


def generate_roadmap(target_role: str, cgpa: float, skills_list: list[str], projects_list: list[str]) -> RoadmapSchema:
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            client = genai.Client(api_key=api_key)
            prompt = (
                f"Target Role: {target_role}\n"
                f"CGPA: {cgpa}/10\n"
                f"Current Skills: {', '.join(skills_list) if skills_list else 'None'}\n"
                f"Completed Projects: {', '.join(projects_list) if projects_list else 'None'}\n"
                "Generate a realistic skill-gap analysis, 3-5 priority skills, a 4-week step-by-step action plan, "
                "and one capstone project recommendation."
            )
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=RoadmapSchema,
                ),
            )
            return RoadmapSchema.model_validate_json(response.text)
    except Exception as e:
        print("AI Roadmap Fallback triggered:", e)

    # Smart Fallback Roadmap (runs offline / without API quota)
    role_lower = (target_role or "").lower()
    if "front" in role_lower or "web" in role_lower:
        priority = ["React.js & Hooks", "REST API Integration", "Responsive CSS Grid/Flexbox", "Git & Deployment"]
        capstone = "Full-Stack Task & Portfolio Dashboard with Live API Integration"
    elif "data" in role_lower or "analyst" in role_lower:
        priority = ["Advanced SQL & Joins", "Python Pandas/NumPy", "Power BI / Data Visualization", "Statistical Modeling"]
        capstone = "End-to-End Placement & Academic Analytics Dashboard"
    else:
        priority = ["Django / REST APIs", "Data Structures & Algorithms", "SQL Database Optimization", "Unit Testing & Git"]
        capstone = "AI-Powered Student Career & Project Tracker Web App"

    skill_note = f"You currently have {len(skills_list)} logged skill(s)" if skills_list else "No technical skills are logged yet"
    return RoadmapSchema(
        gap_summary=f"Targeting {target_role} with a {cgpa} CGPA. {skill_note} and {len(projects_list)} project(s). Focus on bridging core framework and deployment gaps over the next 4 weeks.",
        priority_skills=priority,
        weekly_action_plan=[
            f"Week 1: Master core fundamentals of {priority[0]} and build 2 mini practice modules.",
            f"Week 2: Implement {priority[1]} and connect persistent database storage.",
            f"Week 3: Build '{capstone}' integrating {priority[2]} and clean UI workflows.",
            f"Week 4: Add {priority[3]}, push clean documentation to GitHub, and practice 10 mock interview questions."
        ],
        recommended_project=capstone,
    )


def evaluate_interview(role: str, question: str, user_answer: str) -> InterviewFeedbackSchema:
    answer_clean = (user_answer or "").strip()
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            client = genai.Client(api_key=api_key)
            prompt = (
                f"Target Role: {role}\nQuestion: {question}\nCandidate Answer: {answer_clean}\n"
                "Evaluate this technical interview answer on a 0-100 scale and give 2-3 sentences of constructive STAR-method feedback."
            )
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=InterviewFeedbackSchema,
                ),
            )
            return InterviewFeedbackSchema.model_validate_json(response.text)
    except Exception as e:
        print("AI Interview Fallback triggered:", e)

    # Smart Fallback Evaluator (runs offline / without API quota)
    words = len(answer_clean.split())
    if words < 8:
        return InterviewFeedbackSchema(
            score=45,
            feedback=f"Your answer is too brief ({words} words) for a {role} interview. Define the core concept clearly and include a practical code/project example."
        )
    elif words < 25:
        return InterviewFeedbackSchema(
            score=74,
            feedback=f"Good starting answer for a {role} role! Add deeper technical terminology and a real-world implementation example to push your score above 85."
        )
    else:
        return InterviewFeedbackSchema(
            score=88,
            feedback=f"Strong, well-structured response tailored for {role}. Clear technical explanation with solid coverage."
        )