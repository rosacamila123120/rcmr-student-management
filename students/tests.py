from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Course, Teacher


class CourseCrudTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='teacher', password='test-password')
        self.client.login(username='teacher', password='test-password')

    def test_course_create_update_and_delete(self):
        create_response = self.client.post(reverse('course_create'), {
            'code': 'CS101',
            'name': 'Introduction to Computing',
            'department': 'Computer Science',
            'credits': 3,
            'description': 'Foundations of computing.',
            'is_active': 'on',
        })
        self.assertRedirects(create_response, reverse('course_list'))

        course = Course.objects.get(code='CS101')
        update_response = self.client.post(reverse('course_update', args=[course.pk]), {
            'code': 'CS101',
            'name': 'Computing Fundamentals',
            'department': 'Computer Science',
            'credits': 4,
            'description': 'Updated description.',
            'is_active': 'on',
        })
        self.assertRedirects(update_response, reverse('course_list'))
        course.refresh_from_db()
        self.assertEqual(course.name, 'Computing Fundamentals')
        self.assertEqual(course.credits, 4)

        delete_response = self.client.post(reverse('course_delete', args=[course.pk]))
        self.assertRedirects(delete_response, reverse('course_list'))
        self.assertFalse(Course.objects.filter(pk=course.pk).exists())

    def test_course_list_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('course_list'))
        self.assertEqual(response.status_code, 302)


class TeacherCrudTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='admin', password='test-password')
        self.client.login(username='admin', password='test-password')

    def test_teacher_create_update_and_delete(self):
        create_response = self.client.post(reverse('teacher_create'), {
            'teacher_id': 'TCH001',
            'first_name': 'Maria',
            'last_name': 'Santos',
            'email': 'maria@example.com',
            'department': 'Computer Science',
            'specialization': 'Software Development',
            'status': 'active',
        })
        self.assertRedirects(create_response, reverse('teacher_list'))

        teacher = Teacher.objects.get(teacher_id='TCH001')
        update_response = self.client.post(reverse('teacher_update', args=[teacher.pk]), {
            'teacher_id': 'TCH001',
            'first_name': 'Maria',
            'last_name': 'Santos',
            'email': 'maria@example.com',
            'department': 'Information Technology',
            'specialization': 'Database Systems',
            'status': 'leave',
        })
        self.assertRedirects(update_response, reverse('teacher_list'))
        teacher.refresh_from_db()
        self.assertEqual(teacher.department, 'Information Technology')
        self.assertEqual(teacher.status, 'leave')

        delete_response = self.client.post(reverse('teacher_delete', args=[teacher.pk]))
        self.assertRedirects(delete_response, reverse('teacher_list'))
        self.assertFalse(Teacher.objects.filter(pk=teacher.pk).exists())

    def test_teacher_list_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('teacher_list'))
        self.assertEqual(response.status_code, 302)
