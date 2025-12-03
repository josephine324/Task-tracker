from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from django_filters.rest_framework import DjangoFilterBackend

from .models import Task, Habit, HabitLog
from .serializers import (
    UserRegistrationSerializer,
    CustomTokenObtainPairSerializer,
    TaskSerializer,
    HabitSerializer,
    HabitLogSerializer,
    HabitHistorySerializer,
)


class RegisterView(viewsets.ViewSet):
    """
    ViewSet for user registration.
    """
    permission_classes = [AllowAny]

    def create(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                },
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(TokenObtainPairView):
    """
    Custom login view using JWT.
    """
    serializer_class = CustomTokenObtainPairSerializer


class LogoutView(viewsets.ViewSet):
    """
    ViewSet for user logout (blacklist refresh token).
    """
    permission_classes = [IsAuthenticated]

    def create(self, request):
        try:
            refresh_token = request.data.get('refresh_token')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
                return Response({'message': 'Successfully logged out.'}, status=status.HTTP_200_OK)
            return Response({'error': 'Refresh token required.'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': 'Invalid token.'}, status=status.HTTP_400_BAD_REQUEST)


class TaskViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Task CRUD operations with filtering.
    """
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_completed', 'priority']
    search_fields = ['title', 'description']
    ordering_fields = ['due_date', 'created_at', 'priority']
    ordering = ['-created_at']

    def get_queryset(self):
        """
        Return tasks for the authenticated user only.
        """
        queryset = Task.objects.filter(user=self.request.user)
        
        # Filter by due date
        due_date = self.request.query_params.get('due_date', None)
        if due_date:
            queryset = queryset.filter(due_date=due_date)
        
        return queryset

    def perform_create(self, serializer):
        """
        Set the user to the current authenticated user when creating a task.
        """
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['patch'])
    def complete(self, request, pk=None):
        """
        Mark a task as completed.
        """
        task = self.get_object()
        task.is_completed = True
        task.save()
        serializer = self.get_serializer(task)
        return Response(serializer.data)


class HabitViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Habit CRUD operations.
    """
    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated]
    ordering = ['-created_at']

    def get_queryset(self):
        """
        Return habits for the authenticated user only.
        """
        return Habit.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """
        Set the user to the current authenticated user when creating a habit.
        """
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def mark_today(self, request, pk=None):
        """
        Mark a habit as completed for today.
        """
        habit = self.get_object()
        today = timezone.now().date()
        
        habit_log, created = HabitLog.objects.get_or_create(
            habit=habit,
            date=today,
            defaults={'completed': True}
        )
        
        if not created:
            habit_log.completed = True
            habit_log.save()
        
        serializer = HabitLogSerializer(habit_log)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        """
        Get habit completion history.
        """
        habit = self.get_object()
        serializer = HabitHistorySerializer(habit)
        return Response(serializer.data)


class StatsView(viewsets.ViewSet):
    """
    ViewSet for productivity statistics.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """
        Get productivity statistics for the authenticated user.
        """
        user = request.user
        today = timezone.now().date()
        week_ago = today - timedelta(days=7)

        # Task statistics
        total_tasks = Task.objects.filter(user=user).count()
        completed_tasks = Task.objects.filter(user=user, is_completed=True).count()
        tasks_this_week = Task.objects.filter(
            user=user,
            is_completed=True,
            updated_at__date__gte=week_ago
        ).count()

        # Habit statistics
        total_habits = Habit.objects.filter(user=user).count()
        habit_completions_today = HabitLog.objects.filter(
            habit__user=user,
            date=today,
            completed=True
        ).count()

        # Calculate longest habit streak
        habits = Habit.objects.filter(user=user)
        longest_streak = 0
        for habit in habits:
            streak = habit.get_longest_streak()
            if streak > longest_streak:
                longest_streak = streak

        # Weekly progress
        week_start = today - timedelta(days=today.weekday())
        tasks_completed_this_week = Task.objects.filter(
            user=user,
            is_completed=True,
            updated_at__date__gte=week_start
        ).count()

        # Monthly progress
        month_start = today.replace(day=1)
        tasks_completed_this_month = Task.objects.filter(
            user=user,
            is_completed=True,
            updated_at__date__gte=month_start
        ).count()

        stats = {
            'tasks': {
                'total': total_tasks,
                'completed': completed_tasks,
                'completed_this_week': tasks_this_week,
                'completed_this_month': tasks_completed_this_month,
            },
            'habits': {
                'total': total_habits,
                'completed_today': habit_completions_today,
            },
            'streaks': {
                'longest_habit_streak': longest_streak,
            },
            'summary': {
                'total_tasks_and_habits_completed': completed_tasks + HabitLog.objects.filter(
                    habit__user=user,
                    completed=True
                ).count(),
            }
        }

        return Response(stats)

