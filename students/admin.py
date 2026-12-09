from django.contrib import admin

from .models import Course, Student, Teacher


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        'student_id',
        'first_name',
        'last_name',
        'email',
        'course',
        'year_level',
    )
    list_display_links = ('student_id', 'first_name', 'last_name')

    search_fields = (
        'student_id',
        'first_name',
        'last_name',
        'email',
        'course',
    )

    list_filter = ('course', 'year_level')
    ordering = ('last_name', 'first_name')
    list_per_page = 25


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'department', 'credits', 'is_active')
    list_display_links = ('code', 'name')
    search_fields = ('code', 'name', 'department')
    list_filter = ('department', 'is_active')
    ordering = ('code', 'name')


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('teacher_id', 'first_name', 'last_name', 'email', 'department', 'status')
    list_display_links = ('teacher_id', 'first_name', 'last_name')
    search_fields = ('teacher_id', 'first_name', 'last_name', 'email', 'department', 'specialization')
    list_filter = ('department', 'status')
    ordering = ('last_name', 'first_name')
