
from django.urls import path
from . import views
from django.views.generic import RedirectView

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', RedirectView.as_view(pattern_name='student_list', permanent=False)),
    path('students/', views.student_list, name='student_list'),
    path('export/', views.student_export, name='student_export'),
    path('add/', views.student_create, name='student_create'),
    path('edit/<int:pk>/', views.student_update, name='student_update'),
    path('delete/<int:pk>/', views.student_delete, name='student_delete'),
    path('courses/', views.course_list, name='course_list'),
    path('courses/export/', views.course_export, name='course_export'),
    path('courses/add/', views.course_create, name='course_create'),
    path('courses/edit/<int:pk>/', views.course_update, name='course_update'),
    path('courses/delete/<int:pk>/', views.course_delete, name='course_delete'),
    path('teachers/', views.teacher_list, name='teacher_list'),
    path('teachers/export/', views.teacher_export, name='teacher_export'),
    path('teachers/add/', views.teacher_create, name='teacher_create'),
    path('teachers/edit/<int:pk>/', views.teacher_update, name='teacher_update'),
    path('teachers/delete/<int:pk>/', views.teacher_delete, name='teacher_delete'),
]
