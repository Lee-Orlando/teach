from django.urls import path
from .views import (
    login_view, register_view, logout_view, home_view, courses_list,
    student_dashboard, teacher_dashboard, admin_dashboard,
    enroll_course, drop_course, create_course, edit_course, delete_course,
    course_detail, admin_manage_views, edit_course_views, reset_course_views,
    create_learning_space, manage_learning_space, learning_space_view, delete_space_message
)

urlpatterns = [
    # 认证相关
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('register/student/', lambda request: register_view(request, 'student'), name='register_student'),
    path('register/teacher/', lambda request: register_view(request, 'teacher'), name='register_teacher'),
    path('register/admin/', lambda request: register_view(request, 'admin'), name='register_admin'),
    
    # 首页 - 只显示点击量前十课程
    path('', home_view, name='home'),
    # 全部课程列表页面
    path('courses/', courses_list, name='courses_list'),
    
    # 仪表板
    path('student/dashboard/', student_dashboard, name='student_dashboard'),
    path('teacher/dashboard/', teacher_dashboard, name='teacher_dashboard'),
    path('administrator/dashboard/', admin_dashboard, name='admin_dashboard'),
    
    # 学生操作
    path('enroll/<int:course_id>/', enroll_course, name='enroll_course'),
    path('drop/<int:course_id>/', drop_course, name='drop_course'),
    
    # 教师操作
    path('teacher/create/', create_course, name='create_course'),
    path('teacher/edit/<int:course_id>/', edit_course, name='edit_course'),
    path('teacher/delete/<int:course_id>/', delete_course, name='delete_course'),
    
    # 课程详情
    path('course/<int:course_id>/', course_detail, name='course_detail'),
    
    # 管理员点击量管理功能
    path('administrator/manage-views/', admin_manage_views, name='admin_manage_views'),
    path('administrator/edit-views/', edit_course_views, name='edit_course_views'),
    path('administrator/reset-views/<int:course_id>/', reset_course_views, name='reset_course_views'),
    
    # 学习空间相关
    path('course/<int:course_id>/create-space/', create_learning_space, name='create_learning_space'),
    path('learning-space/<int:space_id>/manage/', manage_learning_space, name='manage_learning_space'),
    path('learning-space/<int:space_id>/', learning_space_view, name='learning_space_view'),
    path('learning-space/message/<int:message_id>/delete/', delete_space_message, name='delete_space_message'),
]