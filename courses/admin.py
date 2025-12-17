from django.contrib import admin
from .models import UserProfile, Course, Enrollment

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'user_type')
    list_filter = ('user_type',)
    search_fields = ('user__username', 'user__email')

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'teacher', 'credits', 'capacity', 'enrolled_count', 'created_at')
    list_filter = ('teacher',)
    search_fields = ('name', 'description')
    
    def enrolled_count(self, obj):
        return obj.enrollments.count()
    enrolled_count.short_description = '已选人数'

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'enrolled_at')
    list_filter = ('course',)
    search_fields = ('student__username', 'course__name')
