from django.contrib import admin
from .models import Task, Habit, HabitLog


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'due_date', 'is_completed', 'priority', 'created_at')
    list_filter = ('is_completed', 'priority', 'created_at')
    search_fields = ('title', 'description', 'user__username')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'created_at')
    search_fields = ('name', 'user__username')
    readonly_fields = ('created_at',)


@admin.register(HabitLog)
class HabitLogAdmin(admin.ModelAdmin):
    list_display = ('habit', 'date', 'completed', 'created_at')
    list_filter = ('completed', 'date', 'created_at')
    search_fields = ('habit__name', 'habit__user__username')
    readonly_fields = ('created_at',)

