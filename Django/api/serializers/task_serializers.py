from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from api.serializers.user_serializers import UserSerializer
from task.models import ActiveTask, SubTask, Task

class TaskCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model=Task
        fields = '__all__'
        
        
class TaskSerializer(serializers.ModelSerializer):
    project_name = serializers.SerializerMethodField()
    deadline = serializers.SerializerMethodField()
    created_at = serializers.SerializerMethodField()
    is_performer = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = [
            "id", 
            'project_name',
            'project', 
            'name', 
            'description', 
            'deadline', 
            'created_at', 
            'status',
            'is_performer'
        ]

    @extend_schema_field(OpenApiTypes.STR)
    def get_project_name(self, obj):
        return obj.project.title

    @extend_schema_field(OpenApiTypes.STR)
    def get_deadline(self, obj):
        return obj.deadline.strftime("%d/%m/%Y | %H:%M")

    @extend_schema_field(OpenApiTypes.STR)
    def get_created_at(self, obj):
        return obj.created_at.strftime("%d/%m/%Y")

    @extend_schema_field(OpenApiTypes.BOOL)
    def get_is_performer(self, obj):
        if hasattr(obj, 'is_performer'):
            return obj.is_performer
        else:
            return False
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        context = kwargs.get('context', {})

        if "method" in context and context['method'] == 'get':
            self.fields.pop('project')


class ShortTaskSerializer(serializers.ModelSerializer):
    #TODO Сделать укороченый сериализатор для оптимизации

    class Meta:
        model = Task
        fields = [
            "id", 
            'name', 
            'description', 
            'deadline', 
            'created_at', 
            'status'
        ]

class ActiveTaskSerializer(serializers.ModelSerializer):
    task = TaskSerializer()
    date_add = serializers.SerializerMethodField()
    
    class Meta:
        model = ActiveTask
        fields = [
            'task',
            'date_add'
        ]

    def get_date_add(self, obj):
        return obj.date_add.strftime("%d %m %Y, %I:%M%p")


class SubTaskSerializer(serializers.ModelSerializer):

    class Meta:
        model = SubTask
        fields = [
            "id",
            "title",
            "description",
            "priority",
            'created_at',
            "is_closed"
        ]


class StartSessionSerializer(serializers.Serializer):
    task_id = serializers.CharField(required=True, min_length=1)

    def validate_task_id(self, task_id):
        task_id = int(task_id)
        return task_id


class SessionTimeSerializer(serializers.Serializer):
    time = serializers.IntegerField(min_value=0)