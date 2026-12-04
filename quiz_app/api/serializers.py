"""Serializers for quizzes and questions."""

from rest_framework import serializers

from quiz_app.models import Question, Quiz
from quiz_app.utils import InvalidVideoUrlError, extract_video_id


class QuestionSerializer(serializers.ModelSerializer):
    """Read-only representation of one question."""

    class Meta:
        model = Question
        fields = [
            "id",
            "question_title",
            "question_options",
            "answer",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class QuizSerializer(serializers.ModelSerializer):
    """Quiz with all questions. Only title and description are writable."""

    questions = QuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = [
            "id",
            "title",
            "description",
            "created_at",
            "updated_at",
            "video_url",
            "questions",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "video_url"]
        extra_kwargs = {"description": {"allow_blank": True}}


class QuizCreateSerializer(serializers.Serializer):
    """Validate the YouTube URL sent to create a quiz."""

    url = serializers.URLField(max_length=500)

    def validate_url(self, value):
        """Accept only real YouTube video URLs (400 otherwise)."""
        try:
            extract_video_id(value)
        except InvalidVideoUrlError as error:
            raise serializers.ValidationError(str(error))
        return value
