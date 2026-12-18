
from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone

from .models import Candidate, InterviewRound
from .resume_reader import extract_resume_text
from .resume_analyzer import analyze_resume
from .question_generator import generate_round_questions
from .answer_evaluator import evaluate_answer


ROUND_ORDER = ["Aptitude", "Technical", "HR"]

ROUND_COUNTS = {
    "Aptitude": 5,
    "Technical": 5,
    "HR": 3
}

PASS_MARK = 6


# =====================================
# EMAIL NOTIFICATION FUNCTION
# =====================================

def send_round_notification(candidate, interview, next_round=None):

    if interview.notification_sent:
        return

    today = timezone.localdate()

    # Calculate next round date
    if interview.status == "Pass" and next_round:
        interview.next_round_date = today + timedelta(days=1)
    else:
        interview.next_round_date = None

    interview.save()

    subject = ""
    message = ""

    # ROUND PASS
    if interview.status == "Pass" and next_round:

        subject = f"Congratulations! You Passed the {interview.round_name} Round"

        message = f"""
Dear {candidate.name},

Congratulations!

You have successfully passed the {interview.round_name} Round.

Your Interview Details:

Department: {candidate.department}
Job Role: {candidate.role}
Completed Round: {interview.round_name}
Status: PASS
Completed Date: {today.strftime('%d-%m-%Y')}

Your Next Round Details:

Next Round: {next_round}
Interview Date: {interview.next_round_date.strftime('%d-%m-%Y')}

Keep preparing and give your best in the next round.

We wish you all the best!

AI Mock Interview Team
"""

    # FINAL HR PASS
    elif interview.status == "Pass" and interview.round_name == "HR":

        subject = "Congratulations! You Are Selected!"

        message = f"""
Dear {candidate.name},

Congratulations!

You have successfully cleared all three rounds
of the AI Mock Interview.

Your Final Interview Result:

Department: {candidate.department}
Job Role: {candidate.role}

Aptitude: PASS
Technical: PASS
HR: PASS

Final Status: SELECTED

Date: {today.strftime('%d-%m-%Y')}

Congratulations! You're Job Ready!

We appreciate your hard work and effort.

All the Best for Your Future!

AI Mock Interview Team
"""

    # ROUND FAIL
    elif interview.status == "Fail":

        subject = f"Your {interview.round_name} Round Result - Keep Moving Forward"

        message = f"""
Dear {candidate.name},

Thank you for attending the {interview.round_name} Round.

Unfortunately, you have not cleared this round.

Your Interview Details:

Department: {candidate.department}
Job Role: {candidate.role}
Round: {interview.round_name}
Status: NOT PASSED
Score: {interview.total_score}/10
Date: {today.strftime('%d-%m-%Y')}

Please don't lose confidence.

Every failure is an opportunity to learn and improve.

Identify your mistakes, practise regularly,
improve your skills and try again.

Believe in yourself. Your success will come
with continuous effort.

All the Best for Your Future!

AI Mock Interview Team
"""

        if interview.round_name == "HR":
            subject = "Your Final Interview Result - Keep Moving Forward"

            message = f"""
Dear {candidate.name},

Thank you for attending all three rounds
of the AI Mock Interview.

Unfortunately, you have not been selected this time.

Final Status: NOT SELECTED
Date: {today.strftime('%d-%m-%Y')}

Don't lose confidence.

Every interview is a learning experience.
Keep improving your skills and continue trying.

Your opportunity will come.

All the Best for Your Future!

AI Mock Interview Team
"""

    # SEND EMAIL
    try:

        result = send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[candidate.email],
            fail_silently=False
        )

        if result == 1:
            interview.notification_sent = True
            interview.save(update_fields=["notification_sent"])
            print(f"EMAIL SENT: {candidate.email}")

    except Exception as e:

        print("EMAIL NOTIFICATION ERROR:", str(e))


# =====================================
# DASHBOARD
# =====================================

def dashboard(request):

    total_candidates = Candidate.objects.count()

    recent_candidates = Candidate.objects.order_by(
        "-created_at"
    )[:5]

    return render(request, "interview/dashboard.html", {
        "total_candidates": total_candidates,
        "recent_candidates": recent_candidates
    })


# =====================================
# CANDIDATE REGISTRATION
# =====================================

def register(request):

    if request.method == "POST":

        name = request.POST.get("name")
        email = request.POST.get("email")
        resume = request.FILES.get("resume")
        department = request.POST.get("department")
        role = request.POST.get("role")
        experience = request.POST.get("experience")

        if not resume:

            messages.error(request, "Please upload your resume.")
            return render(request, "interview/register.html")

        candidate = Candidate.objects.create(
            name=name,
            email=email,
            resume=resume,
            department=department,
            role=role,
            experience=experience
        )

        try:

            resume_text = extract_resume_text(candidate.resume.path)
            resume_data = analyze_resume(resume_text)

        except Exception as e:

            print("RESUME ERROR:", str(e))

            candidate.delete()

            messages.error(
                request,
                "Unable to read your resume. Please upload a valid PDF."
            )

            return render(request, "interview/register.html")

        request.session["candidate_id"] = candidate.id
        request.session["resume_data"] = resume_data

        return redirect("interview_setup")

    return render(request, "interview/register.html")


# =====================================
# INTERVIEW SETUP
# =====================================

def interview_setup(request):

    candidate_id = request.session.get("candidate_id")

    if not candidate_id:
        return redirect("register")

    candidate = get_object_or_404(
        Candidate,
        id=candidate_id
    )

    if request.method == "POST":

        return redirect(
            "interview_round",
            round_name="Aptitude"
        )

    return render(
        request,
        "interview/interview_setup.html",
        {
            "candidate": candidate
        }
    )


# =====================================
# INTERVIEW ROUND
# =====================================

def interview_round(request, round_name):

    candidate_id = request.session.get("candidate_id")

    if not candidate_id:
        return redirect("register")

    if round_name not in ROUND_ORDER:
        return redirect("dashboard")

    candidate = get_object_or_404(
        Candidate,
        id=candidate_id
    )

    resume_data = request.session.get("resume_data", {})

    current_index = ROUND_ORDER.index(round_name)

    # Previous round must be passed
    if current_index > 0:

        previous_round_name = ROUND_ORDER[current_index - 1]

        previous_round = InterviewRound.objects.filter(
            candidate=candidate,
            round_name=previous_round_name
        ).order_by("-created_at").first()

        if not previous_round or previous_round.status != "Pass":

            messages.error(
                request,
                "You must pass the previous round first."
            )

            return redirect("dashboard")

        # Check next round date
        if previous_round.next_round_date:
            if timezone.localdate() < previous_round.next_round_date:

                messages.info(
                    request,
                    f"Your {round_name} round is scheduled for "
                    f"{previous_round.next_round_date.strftime('%d-%m-%Y')}."
                )

                return redirect("dashboard")

    # Get current round
    interview = InterviewRound.objects.filter(
        candidate=candidate,
        round_name=round_name
    ).order_by("-created_at").first()

    if interview and interview.status != "Pending":

        return redirect(
            "round_result",
            round_name=round_name
        )

    # Generate questions only once
    if not interview:

        try:

            questions = generate_round_questions(
                candidate.role,
                candidate.experience,
                resume_data,
                round_name
            )

            if len(questions) != ROUND_COUNTS[round_name]:

                raise ValueError(
                    "Incorrect question count generated."
                )

            interview = InterviewRound.objects.create(
                candidate=candidate,
                round_name=round_name,
                questions=questions,
                status="Pending"
            )

        except Exception as e:

            print("QUESTION GENERATION ERROR:", str(e))

            messages.error(
                request,
                "Unable to generate interview questions. Please try again."
            )

            return redirect("interview_setup")

    question_list = interview.questions

    # Submit answers and evaluate
    if request.method == "POST":

        evaluation_results = []

        try:

            for i, question_data in enumerate(
                question_list,
                start=1
            ):

                answer = request.POST.get(
                    f"answer_{i}",
                    ""
                ).strip()

                evaluation = evaluate_answer(
                    question_data["question"],
                    answer,
                    round_name,
                    candidate.role
                )

                evaluation_results.append({

                    "question": question_data["question"],
                    "answer": answer,
                    "expected_answer": question_data["expected_answer"],
                    "explanation": question_data["explanation"],

                    "status": evaluation.get(
                        "status",
                        "Needs Improvement"
                    ),

                    "score": float(
                        evaluation.get("score", 0)
                    ),

                    "correct_answer": evaluation.get(
                        "correct_answer",
                        question_data["expected_answer"]
                    ),

                    "evaluation_explanation": evaluation.get(
                        "explanation",
                        question_data["explanation"]
                    ),

                    "mistakes": evaluation.get("mistakes", ""),
                    "suggestion": evaluation.get("suggestion", "")

                })

        except Exception as e:

            print("ANSWER EVALUATION ERROR:", str(e))

            messages.error(
                request,
                "Answer evaluation failed. Please try submitting again."
            )

            return render(
                request,
                "interview/questions.html",
                {
                    "candidate": candidate,
                    "round_name": round_name,
                    "question_list": question_list
                }
            )

        # Calculate average score
        total_score = sum(
            item["score"] for item in evaluation_results
        )

        average_score = round(
            total_score / len(evaluation_results),
            2
        ) if evaluation_results else 0

        status = (
            "Pass"
            if average_score >= PASS_MARK
            else "Fail"
        )

        interview.answers = evaluation_results
        interview.total_score = average_score
        interview.status = status
        interview.save()

        # Find next round
        next_round = None

        if (
            status == "Pass"
            and current_index < len(ROUND_ORDER) - 1
        ):

            next_round = ROUND_ORDER[current_index + 1]

        # Send automatic email
        send_round_notification(
            candidate,
            interview,
            next_round
        )

        return redirect(
            "round_result",
            round_name=round_name
        )

    return render(
        request,
        "interview/questions.html",
        {
            "candidate": candidate,
            "round_name": round_name,
            "question_list": question_list
        }
    )


# =====================================
# ROUND RESULT
# =====================================

def round_result(request, round_name):

    candidate_id = request.session.get("candidate_id")

    if not candidate_id:
        return redirect("register")

    if round_name not in ROUND_ORDER:
        return redirect("dashboard")

    candidate = get_object_or_404(
        Candidate,
        id=candidate_id
    )

    interview = get_object_or_404(
        InterviewRound,
        candidate=candidate,
        round_name=round_name
    )

    current_index = ROUND_ORDER.index(round_name)

    next_round = None

    if (
        interview.status == "Pass"
        and current_index < len(ROUND_ORDER) - 1
    ):

        next_round = ROUND_ORDER[current_index + 1]

    return render(
        request,
        "interview/result.html",
        {
            "candidate": candidate,
            "round_name": round_name,
            "evaluation_results": interview.answers,
            "total_score": interview.total_score,
            "status": interview.status,
            "next_round": next_round,
            "next_round_date": interview.next_round_date,
            "is_final_round": round_name == "HR"
        }
    )


# =====================================
# FINAL RESULT
# =====================================

def final_result(request):

    candidate_id = request.session.get("candidate_id")

    if not candidate_id:
        return redirect("register")

    candidate = get_object_or_404(
        Candidate,
        id=candidate_id
    )

    hr_round = InterviewRound.objects.filter(
        candidate=candidate,
        round_name="HR"
    ).order_by("-created_at").first()

    if not hr_round or hr_round.status == "Pending":

        return redirect("dashboard")

    selected = hr_round.status == "Pass"

    return render(
        request,
        "interview/final_result.html",
        {
            "candidate": candidate,
            "hr_round": hr_round,
            "selected": selected,
            "evaluation_results": hr_round.answers,
            "total_score": hr_round.total_score
        }
    )
