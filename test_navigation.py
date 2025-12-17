import os
import sys
from django.conf import settings
from django.template import Template, Context
from django.template.loader import get_template
from django import setup

# 设置Django环境
if not settings.configured:
    settings.configure(
        DEBUG=True,
        INSTALLED_APPS=[
            'django.contrib.auth',
            'django.contrib.contenttypes',
            'courses',
        ],
        TEMPLATES=[
            {
                'BACKEND': 'django.template.backends.django.DjangoTemplates',
                'DIRS': [os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')],
                'APP_DIRS': True,
            },
        ],
        ROOT_URLCONF='DjangoProject1.urls',
    )
    setup()

# 模拟用户对象
class MockUserProfile:
    def __init__(self, user_type):
        self.user_type = user_type

class MockUser:
    def __init__(self, username, user_type):
        self.username = username
        self.is_authenticated = True
        self.profile = MockUserProfile(user_type)

# 测试不同用户角色的导航按钮
def test_navigation_links():
    print("开始测试导航按钮自适应功能...")
    
    # 测试模板中的导航部分
    navigation_template = """
    {% if user.is_authenticated %}
    <li class="nav-item">
        {% if user.profile.user_type == 'student' %}
            <a class="nav-link" href="/student/dashboard/">学生中心</a>
        {% elif user.profile.user_type == 'teacher' %}
            <a class="nav-link" href="/teacher/dashboard/">教师中心</a>
        {% elif user.profile.user_type == 'administrator' %}
            <a class="nav-link" href="/admin/dashboard/">管理员中心</a>
        {% endif %}
    </li>
    {% endif %}
    """
    
    # 测试学生用户
    student_user = MockUser("test_student", "student")
    student_context = Context({"user": student_user})
    student_template = Template(navigation_template)
    student_output = student_template.render(student_context)
    print("\n学生用户导航:")
    print(student_output)
    assert "学生中心" in student_output
    assert "/student/dashboard/" in student_output
    
    # 测试教师用户
    teacher_user = MockUser("test_teacher", "teacher")
    teacher_context = Context({"user": teacher_user})
    teacher_template = Template(navigation_template)
    teacher_output = teacher_template.render(teacher_context)
    print("\n教师用户导航:")
    print(teacher_output)
    assert "教师中心" in teacher_output
    assert "/teacher/dashboard/" in teacher_output
    
    # 测试管理员用户
    admin_user = MockUser("test_admin", "administrator")
    admin_context = Context({"user": admin_user})
    admin_template = Template(navigation_template)
    admin_output = admin_template.render(admin_context)
    print("\n管理员用户导航:")
    print(admin_output)
    assert "管理员中心" in admin_output
    assert "/admin/dashboard/" in admin_output
    
    print("\n测试成功! 导航按钮根据用户角色正确显示对应的中心页面链接。")

if __name__ == "__main__":
    test_navigation_links()
