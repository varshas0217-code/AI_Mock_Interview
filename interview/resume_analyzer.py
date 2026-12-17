
def analyze_resume(resume_text):

    skills_list = [
        "Python",
        "Java",
        "PHP",
        "HTML",
        "CSS",
        "JavaScript",
        "Django",
        "MySQL",
        "SQL",
        "React",
        "Git",
        "Machine Learning"
    ]

    found_skills = []

    for skill in skills_list:
        if skill.lower() in resume_text.lower():
            found_skills.append(skill)

    education_keywords = [
        "BCA",
        "MCA",
        "B.Sc",
        "B.Com",
        "B.Tech",
        "M.Sc",
        "M.Tech",
        "Degree"
    ]

    found_education = []

    for education in education_keywords:
        if education.lower() in resume_text.lower():
            found_education.append(education)

    project_keywords = [
        "Project",
        "Projects",
        "Developed",
        "Application",
        "System"
    ]

    found_projects = []

    for project in project_keywords:
        if project.lower() in resume_text.lower():
            found_projects.append(project)

    return {
        "skills": found_skills,
        "education": found_education,
        "projects": found_projects
    }
