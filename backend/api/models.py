from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta


# Priority choices for tasks
PRIORITY_CHOICES = [
    ('High', 'High'),
    ('Medium', 'Medium'),
    ('Low', 'Low'),
]


class Task(models.Model):
    """
    Task model to store user tasks.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    due_date = models.DateField()
    is_completed = models.BooleanField(default=False)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='Medium')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.user.username}"


class Habit(models.Model):
    """
    Habit model to store user habits.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='habits')
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.user.username}"

    def get_current_streak(self):
        """
        Calculate the current streak for this habit.
        Counts consecutive days from today backwards.
        """
        today = timezone.now().date()
        logs = self.habit_logs.filter(completed=True).order_by('-date')
        
        if not logs.exists():
            return 0
        
        # Get all completed dates as a set for O(1) lookup
        completed_dates = set(logs.values_list('date', flat=True))
        
        # Start from today and count backwards
        streak = 0
        current_date = today
        
        # Check if we can start from today or yesterday
        if today in completed_dates:
            # Start counting from today
            while current_date in completed_dates:
                streak += 1
                current_date -= timedelta(days=1)
        elif (today - timedelta(days=1)) in completed_dates:
            # Start counting from yesterday (if today is not completed)
            current_date = today - timedelta(days=1)
            while current_date in completed_dates:
                streak += 1
                current_date -= timedelta(days=1)
        
        return streak

    def get_longest_streak(self):
        """
        Calculate the longest streak for this habit.
        """
        logs = self.habit_logs.filter(completed=True).order_by('date')
        
        if not logs.exists():
            return 0
        
        longest_streak = 0
        current_streak = 0
        prev_date = None
        
        for log in logs:
            if prev_date is None:
                current_streak = 1
                prev_date = log.date
            else:
                days_diff = (log.date - prev_date).days
                if days_diff == 1:
                    current_streak += 1
                else:
                    longest_streak = max(longest_streak, current_streak)
                    current_streak = 1
                prev_date = log.date
            
            longest_streak = max(longest_streak, current_streak)
        
        return longest_streak


class HabitLog(models.Model):
    """
    HabitLog model to track daily habit completion.
    """
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name='habit_logs')
    date = models.DateField(default=timezone.now)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['habit', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.habit.name} - {self.date} - {'Completed' if self.completed else 'Not Completed'}"

