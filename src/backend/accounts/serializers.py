from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Profile


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password')

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ('phone_number', 'avatar', 'bio', 'date_of_birth', 'city', 'country', 'is_moderator')
        read_only_fields = ('is_moderator',)


class UserSerializer(serializers.ModelSerializer):
    is_moderator = serializers.SerializerMethodField()
    profile = ProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'is_moderator', 'profile')

    def get_is_moderator(self, obj):
        try:
            return obj.profile.is_moderator
        except Exception:
            return False


class ProfileUpdateSerializer(serializers.Serializer):
    username = serializers.CharField(required=False, max_length=150)
    email = serializers.EmailField(required=False)
    first_name = serializers.CharField(required=False, max_length=150, allow_blank=True)
    last_name = serializers.CharField(required=False, max_length=150, allow_blank=True)
    phone_number = serializers.CharField(required=False, max_length=20, allow_blank=True)
    bio = serializers.CharField(required=False, max_length=500, allow_blank=True)
    date_of_birth = serializers.DateField(required=False, allow_null=True)
    city = serializers.CharField(required=False, max_length=100, allow_blank=True)
    country = serializers.CharField(required=False, max_length=100, allow_blank=True)
    avatar = serializers.ImageField(required=False, allow_null=True)

    def validate_username(self, value):
        user = self.context['request'].user
        if User.objects.exclude(pk=user.pk).filter(username=value).exists():
            raise serializers.ValidationError('This username is already taken.')
        return value

    def validate_email(self, value):
        user = self.context['request'].user
        if User.objects.exclude(pk=user.pk).filter(email=value).exists():
            raise serializers.ValidationError('This email is already in use.')
        return value

    def save(self, **kwargs):
        user = self.context['request'].user
        data = self.validated_data

        for field in ('username', 'email', 'first_name', 'last_name'):
            if field in data:
                setattr(user, field, data[field])
        user.save()

        profile = user.profile
        for field in ('phone_number', 'bio', 'date_of_birth', 'city', 'country'):
            if field in data:
                setattr(profile, field, data[field])
        if 'avatar' in data:
            profile.avatar = data['avatar']
        profile.save()

        return user
