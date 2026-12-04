"""Models for quizzes and their questions."""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

# Every question has exactly this number of answer options.
OPTIONS_PER_QUESTION = 4


class Quiz(models.Model):
    """A quiz generated from one YouTube video."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="quizzes",
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    video_url = models.URLField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "quizzes"

    def __str__(self):
        """Show the title in the admin panel."""
        return self.title


class Question(models.Model):
    """One multiple choice question of a quiz."""

    quiz = models.ForeignKey(
        Quiz, on_delete=models.CASCADE, related_name="questions"
    )
    question_title = models.CharField(max_length=500)
    question_options = models.JSONField(default=list)
    answer = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        """Show the question text in the admin panel."""
        return self.question_title

    def clean(self):
        """Check the options and the answer (used by the admin form)."""
        options = self.question_options
        if not isinstance(options, list) or len(options) != (
            OPTIONS_PER_QUESTION
        ):
            raise ValidationError(
                {"question_options": "Exactly four options are required."}
            )
        if self.answer not in options:
            raise ValidationError(
                {"answer": "The answer must be one of the options."}
            )
