from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from users.models import User
from rest_framework.serializers import ValidationError
from django.utils import timezone


class CreateUserSerializer(serializers.ModelSerializer):
    confirmPassword = serializers.CharField(write_only=True)

    def validate(self, attrs):
        print(attrs)
        email = attrs.get("email", None)
        password = attrs.get("password", None)
        confirm_password = attrs.pop("confirmPassword", None)

        if email and User.objects.filter(email=email).exists():
            raise ValidationError("email exists")

        if not password or not confirm_password:
            raise ValidationError("password and confim password required fields")
        else:
            if password != confirm_password:
                raise ValidationError("passwords not match")

        return attrs

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user

    class Meta:
        model = User
        fields = [
            "id",
            "first_name",
            "last_name",
            "username",
            "password",
            "email",
            "confirmPassword",
        ]


class UserSerializer(serializers.ModelSerializer):
    image_profile_url = serializers.SerializerMethodField()
    last_login = serializers.SerializerMethodField()
    in_group = serializers.SerializerMethodField()
    is_invite_send = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "first_name",
            "last_name",
            "username",
            "email",
            "image_profile",
            "image_profile_url",
            "last_login",
            "in_group",
            "is_invite_send",
        ]

    @extend_schema_field(OpenApiTypes.STR)
    def get_image_profile_url(self, obj):

        if obj.image_profile and hasattr(obj.image_profile, "url"):
            request = self.context.get("request", None)

            if request:
                return request.build_absolute_uri(obj.image_profile.url)
            return obj.image_profile.url

    @extend_schema_field(OpenApiTypes.STR)
    def get_last_login(self, obj):

        localtime = timezone.localtime(obj.last_login)
        return localtime.strftime("%m/%d/%Y, %H:%M")

    @extend_schema_field(OpenApiTypes.BOOL)
    def get_in_group(self, obj)-> bool | None:

        if self.context.get("check_in_group", None):
            return obj.in_group
        else:
            return False

    @extend_schema_field(OpenApiTypes.BOOL)
    def get_is_invite_send(self, obj) -> bool | None:
        if self.context.get("check_in_group", None):
            return obj.is_invite_send
        else:
            return False

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        context = kwargs.get("context", {})

        if context:
            is_admin = context.get("is_admin", None)
            if is_admin == False:
                self.fields.pop("id")

            if not context.get("check_in_group", None):
                self.fields.pop("in_group")
                self.fields.pop("is_invite_send")


class UserPerformerSerializer(serializers.ModelSerializer):
    is_performer = serializers.BooleanField(read_only=True, default=False)

    class Meta:
        model = User
        fields = ["id", "username", "image_profile", "is_performer"]

    def get_image_profile(self, obj):

        if obj.image_profile and hasattr(obj.image_profile, "url"):
            request = self.context.get("request", None)

            if request:
                return request.build_absolute_uri(obj.image_profile.url)
            return obj.image_profile.url


class UserProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ['id', 'first_name', 'last_name', 'username', 'email']