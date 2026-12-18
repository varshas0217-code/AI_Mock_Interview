
from django.db import models


class Candidate(models.Model):

    name = models.CharField(max_length=100)
    email = models.EmailField()
    resume = models.FileField(upload_to='resumes/')

    department = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    experience = models.CharField(max_length=50)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class InterviewRound(models.Model):

    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name='rounds'
    )

    round_name = models.CharField(max_length=50)

    questions = models.JSONField(default=list)

    answers = models.JSONField(default=list)

    total_score = models.FloatField(default=0)

    status = models.CharField(
        max_length=20,
        default='Pending'
    )

    # Automatically calculated next round date
    next_round_date = models.DateField(
        null=True,
        blank=True
    )

    # Prevent duplicate email notifications
    notification_sent = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.candidate.name} - {self.round_name}"
