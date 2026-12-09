import csv
from functools import reduce
from operator import or_

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.html import format_html

from .forms import CourseForm, StudentForm, TeacherForm
from .models import Course, Student, Teacher


def login_view(request):
    if request.user.is_authenticated:
        return redirect('student_list')
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        next_url = request.POST.get('next') or request.GET.get('next')
        return redirect(next_url if next_url and next_url.startswith('/') and not next_url.startswith('//') else 'student_list')
    return render(request, 'registration/login.html', {'form': form})


@login_required
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('login')
    return render(request, 'registration/logout_confirm.html')


def filtered_students(request):
    """Apply the directory's supported filters to a student queryset."""
    students = Student.objects.all()
    search_query = request.GET.get('search', '').strip()
    course_filter = request.GET.get('course', '').strip()
    year_filter = request.GET.get('year', '').strip()
    if search_query:
        search_fields = ('student_id', 'first_name', 'last_name', 'email', 'course')
        students = students.filter(reduce(or_, (Q(**{f'{field}__icontains': search_query}) for field in search_fields)))
    if course_filter:
        students = students.filter(course__iexact=course_filter)
    if year_filter.isdigit() and int(year_filter) in dict(Student.YEAR_LEVEL_CHOICES):
        students = students.filter(year_level=int(year_filter))
    return students.order_by('last_name', 'first_name', 'student_id')


@login_required
def student_list(request):
    search_query = request.GET.get('search', '').strip()
    course_filter = request.GET.get('course', '').strip()
    year_filter = request.GET.get('year', '').strip()

    students = filtered_students(request)
    courses = Student.objects.order_by('course').values_list('course', flat=True).distinct()
    course_count = Student.objects.values('course').distinct().count()
    return render(request, 'students/student_list.html', {
        'students': students,
        'search_query': search_query,
        'course_filter': course_filter,
        'year_filter': year_filter,
        'courses': courses,
        'course_count': course_count,
        'total_students': Student.objects.count(),
        'filtered_count': students.count(),
        'year_choices': Student.YEAR_LEVEL_CHOICES,
    })


@login_required
def student_export(request):
    """Download the currently filtered student directory as a CSV file."""
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="students.csv"'
    response.write('\ufeff')  # Excel-friendly UTF-8 BOM.
    writer = csv.writer(response)
    writer.writerow(['Student ID', 'First name', 'Last name', 'Email', 'Course', 'Year level'])
    students = filtered_students(request)
    for student in students:
        writer.writerow([
            student.student_id, student.first_name, student.last_name,
            student.email, student.course, student.get_year_level_display(),
        ])
    return response


@login_required
def student_create(request):
    form = StudentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        student = form.save()
        messages.success(request, format_html('Student <strong>{}</strong> was added.', student.get_full_name()))
        return redirect('student_list')
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Add student', 'student': None})


@login_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, instance=student)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, format_html('Changes to <strong>{}</strong> were saved.', student.get_full_name()))
        return redirect('student_list')
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Edit student', 'student': student})


@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        name = student.get_full_name()
        student.delete()
        messages.success(request, format_html('Student <strong>{}</strong> was deleted.', name))
        return redirect('student_list')
    return render(request, 'students/student_confirm_delete.html', {'student': student})


def filtered_courses(request):
    courses = Course.objects.all()
    search_query = request.GET.get('search', '').strip()
    department_filter = request.GET.get('department', '').strip()
    status_filter = request.GET.get('status', '').strip()

    if search_query:
        courses = courses.filter(
            reduce(or_, (
                Q(code__icontains=search_query),
                Q(name__icontains=search_query),
                Q(department__icontains=search_query),
                Q(description__icontains=search_query),
            ))
        )
    if department_filter:
        courses = courses.filter(department__iexact=department_filter)
    if status_filter == 'active':
        courses = courses.filter(is_active=True)
    elif status_filter == 'inactive':
        courses = courses.filter(is_active=False)
    return courses.order_by('code', 'name')


@login_required
def course_list(request):
    courses = filtered_courses(request)
    departments = Course.objects.order_by('department').values_list('department', flat=True).distinct()
    return render(request, 'students/course_list.html', {
        'courses': courses,
        'departments': departments,
        'search_query': request.GET.get('search', '').strip(),
        'department_filter': request.GET.get('department', '').strip(),
        'status_filter': request.GET.get('status', '').strip(),
        'total_courses': Course.objects.count(),
        'active_courses': Course.objects.filter(is_active=True).count(),
        'filtered_count': courses.count(),
    })


@login_required
def course_export(request):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="courses.csv"'
    response.write('\ufeff')
    writer = csv.writer(response)
    writer.writerow(['Course code', 'Name', 'Department', 'Credits', 'Status', 'Description'])
    for course in filtered_courses(request):
        writer.writerow([
            course.code,
            course.name,
            course.department,
            course.credits,
            'Active' if course.is_active else 'Inactive',
            course.description,
        ])
    return response


@login_required
def course_create(request):
    form = CourseForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        course = form.save()
        messages.success(request, format_html('Course <strong>{}</strong> was added.', course.name))
        return redirect('course_list')
    return render(request, 'students/course_form.html', {
        'form': form,
        'title': 'Add course',
        'course': None,
    })


@login_required
def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk)
    form = CourseForm(request.POST or None, instance=course)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, format_html('Changes to <strong>{}</strong> were saved.', course.name))
        return redirect('course_list')
    return render(request, 'students/course_form.html', {
        'form': form,
        'title': 'Edit course',
        'course': course,
    })


@login_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        name = course.name
        course.delete()
        messages.success(request, format_html('Course <strong>{}</strong> was deleted.', name))
        return redirect('course_list')
    return render(request, 'students/course_confirm_delete.html', {'course': course})


def filtered_teachers(request):
    teachers = Teacher.objects.all()
    search_query = request.GET.get('search', '').strip()
    department_filter = request.GET.get('department', '').strip()
    status_filter = request.GET.get('status', '').strip()

    if search_query:
        search_fields = ('teacher_id', 'first_name', 'last_name', 'email', 'department', 'specialization')
        teachers = teachers.filter(
            reduce(or_, (Q(**{f'{field}__icontains': search_query}) for field in search_fields))
        )
    if department_filter:
        teachers = teachers.filter(department__iexact=department_filter)
    if status_filter in dict(Teacher.STATUS_CHOICES):
        teachers = teachers.filter(status=status_filter)
    return teachers.order_by('last_name', 'first_name', 'teacher_id')


@login_required
def teacher_list(request):
    teachers = filtered_teachers(request)
    departments = Teacher.objects.order_by('department').values_list('department', flat=True).distinct()
    return render(request, 'students/teacher_list.html', {
        'teachers': teachers,
        'departments': departments,
        'search_query': request.GET.get('search', '').strip(),
        'department_filter': request.GET.get('department', '').strip(),
        'status_filter': request.GET.get('status', '').strip(),
        'status_choices': Teacher.STATUS_CHOICES,
        'total_teachers': Teacher.objects.count(),
        'active_teachers': Teacher.objects.filter(status='active').count(),
        'filtered_count': teachers.count(),
    })


@login_required
def teacher_export(request):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="teachers.csv"'
    response.write('\ufeff')
    writer = csv.writer(response)
    writer.writerow(['Teacher ID', 'First name', 'Last name', 'Email', 'Department', 'Specialization', 'Status'])
    for teacher in filtered_teachers(request):
        writer.writerow([
            teacher.teacher_id,
            teacher.first_name,
            teacher.last_name,
            teacher.email,
            teacher.department,
            teacher.specialization,
            teacher.get_status_display(),
        ])
    return response


@login_required
def teacher_create(request):
    form = TeacherForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        teacher = form.save()
        messages.success(request, format_html('Teacher <strong>{}</strong> was added.', teacher.get_full_name()))
        return redirect('teacher_list')
    return render(request, 'students/teacher_form.html', {
        'form': form,
        'title': 'Add teacher',
        'teacher': None,
    })


@login_required
def teacher_update(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    form = TeacherForm(request.POST or None, instance=teacher)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, format_html('Changes to <strong>{}</strong> were saved.', teacher.get_full_name()))
        return redirect('teacher_list')
    return render(request, 'students/teacher_form.html', {
        'form': form,
        'title': 'Edit teacher',
        'teacher': teacher,
    })


@login_required
def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        name = teacher.get_full_name()
        teacher.delete()
        messages.success(request, format_html('Teacher <strong>{}</strong> was deleted.', name))
        return redirect('teacher_list')
    return render(request, 'students/teacher_confirm_delete.html', {'teacher': teacher})
