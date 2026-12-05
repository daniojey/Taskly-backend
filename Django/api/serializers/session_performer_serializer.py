
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field

from api.serializers.user_serializers import UserPerformerSerializer, UserSerializer
from task.models import TaskPerformSession
from rest_framework import serializers


class TaskPerformSessionSerializer(serializers.ModelSerializer):

    class Meta:
        model = TaskPerformSession
        fields = ['id', 'duration', 'is_active','created_at']


class TaskPerformSessionWithUsersSerializer(serializers.ModelSerializer):
    user = UserPerformerSerializer(source='performer')

    class Meta:
        model = TaskPerformSession
        fields = ['id', 'user', 'duration', 'is_active', 'created_at']

    def get_created_at(self, obj):
        return obj.created_at.strftime("%B")


class SessionSerializerWithDate(serializers.ModelSerializer):
    user = UserSerializer(source='performer')
    created_at = serializers.SerializerMethodField()
    duration = serializers.SerializerMethodField()

    class Meta:
        model = TaskPerformSession
        fields = ['id', 'user', 'duration', 'is_active', 'created_at']

    @extend_schema_field(OpenApiTypes.STR)
    def get_created_at(self, obj):
        return obj.created_at.strftime("%B")

    @extend_schema_field(OpenApiTypes.INT)
    def get_duration(self, obj):
        return obj.duration.total_seconds()