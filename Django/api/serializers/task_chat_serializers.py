from re import A

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field, inline_serializer
from rest_framework import serializers
from task.models import TaskComment, TaskImage
from api.serializers.user_serializers import UserSerializer

class TaskChatMessageSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField()
    message = serializers.SerializerMethodField()
    images_urls = serializers.SerializerMethodField()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        context = kwargs.get('context', None)

    class Meta:
        model = TaskComment
        fields = ['id','text', 'user', 'created_at', 'message', 'images_urls', 'answer_to']

    @extend_schema_field(UserSerializer)
    def get_user(self, obj):
        user = UserSerializer(obj.user).data
        return user
    
    @extend_schema_field(OpenApiTypes.STR)
    def get_message(self, obj):
        return obj.text

    @extend_schema_field(
            inline_serializer(
                name="TaskImageUrl",
                fields={
                    'id': serializers.IntegerField(),
                    'filename': serializers.CharField(),
                    'url': serializers.CharField(),
                },
                many=True
            )
    )
    def get_images_urls(self, obj):
        request = self.context.get('request', None)
        
        if hasattr(obj, 'task_images') and obj.task_images:
            urls = []

            for item in obj.task_images:
                if request:
                    urls.append({
                        "id": item.id,
                        'url': request.build_absolute_uri(item.image.url),
                        'filename': item.image.name.split('/')[1]
                    })
                else:
                    urls.append({
                        "id": item.id,
                        'url': item.image.url,
                        'filename': item.image.name.split('/')[1]
                    })
            return urls

        return []


class TaskimageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = TaskImage
        fields = ["id", "title", "image", "image_url"]

    @extend_schema_field(OpenApiTypes.STR)
    def get_image_url(self, obj):
        request = self.context.get("request", None)

        if request:
            return request.build_absolute_uri(obj.image.url)
        else:
            return obj.image.url