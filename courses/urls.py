from django.urls import path
from . import views

urlpatterns = [
    path('', views.CourseListView.as_view(), name='course_list'),  # ✅ name is course_list
    path('<int:pk>/', views.CourseDetailView.as_view(), name='course_detail'),
    path('enroll/<int:course_id>/', views.enroll_course, name='enroll_course'),
    path('enroll/<int:course_id>/', views.enroll_course, name='enroll_course'),
]