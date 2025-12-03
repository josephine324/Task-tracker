from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import Task, Habit, HabitLog


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.
    """
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password2', 'first_name', 'last_name')

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
        )
        return user


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom JWT token serializer to include user info.
    """
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username'] = user.username
        return token


class TaskSerializer(serializers.ModelSerializer):
    """
    Serializer for Task model.
    """
    class Meta:
        model = Task
        fields = ('id', 'title', 'description', 'due_date', 'is_completed', 'priority', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class HabitSerializer(serializers.ModelSerializer):
    """
    Serializer for Habit model.
    """
    current_streak = serializers.SerializerMethodField()
    longest_streak = serializers.SerializerMethodField()

    class Meta:
        model = Habit
        fields = ('id', 'name', 'created_at', 'current_streak', 'longest_streak')
        read_only_fields = ('id', 'created_at', 'current_streak', 'longest_streak')

    def get_current_streak(self, obj):
        return obj.get_current_streak()

    def get_longest_streak(self, obj):
        return obj.get_longest_streak()


class HabitLogSerializer(serializers.ModelSerializer):
    """
    Serializer for HabitLog model.
    """
    class Meta:
        model = HabitLog
        fields = ('id', 'date', 'completed', 'created_at')
        read_only_fields = ('id', 'created_at')


class HabitHistorySerializer(serializers.ModelSerializer):
    """
    Serializer for habit history with logs.
    """
    logs = HabitLogSerializer(many=True, read_only=True)
    current_streak = serializers.SerializerMethodField()
    longest_streak = serializers.SerializerMethodField()

    class Meta:
        model = Habit
        fields = ('id', 'name', 'created_at', 'current_streak', 'longest_streak', 'logs')

    def get_current_streak(self, obj):
        return obj.get_current_streak()

    def get_longest_streak(self, obj):
        return obj.get_longest_streak()

