"""Admin configuration for quizzes and questions."""

from django.contrib import admin

from .models import Question, Quiz


class QuestionInline(admin.StackedInline):
    """Edit the questions directly on the quiz page."""

    model = Question
    extra = 0
    fields = ["question_title", "question_options", "answer"]


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    """Admin page for quizzes including their questions."""

    list_display = ["id", "title", "owner", "created_at", "updated_at"]
    list_display_links = ["id", "title"]
    search_fields = ["title", "description", "owner__username"]
    list_filter = ["created_at"]
    readonly_fields = ["created_at", "updated_at"]
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """Admin page to edit single questions."""

    list_display = ["id", "question_title", "quiz", "answer"]
    search_fields = ["question_title", "quiz__title"]
    list_filter = ["quiz"]
    readonly_fields = ["created_at", "updated_at"]
