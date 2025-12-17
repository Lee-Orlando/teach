import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DjangoProject1.settings')
import django
django.setup()

from django.contrib.auth.models import User
from courses.models import UserProfile, UserType, Course, Enrollment

# 创建教师账户
teacher1 = User.objects.create_user(username='teacher1', password='teacher123')
teacher1_profile = UserProfile.objects.get_or_create(user=teacher1)[0]
teacher1_profile.user_type = UserType.TEACHER
teacher1_profile.save()

teacher2 = User.objects.create_user(username='teacher2', password='teacher123')
teacher2_profile = UserProfile.objects.get_or_create(user=teacher2)[0]
teacher2_profile.user_type = UserType.TEACHER
teacher2_profile.save()

# 创建学生账户
student1 = User.objects.create_user(username='student1', password='student123')
student1_profile = UserProfile.objects.get_or_create(user=student1)[0]
student1_profile.user_type = UserType.STUDENT
student1_profile.save()

student2 = User.objects.create_user(username='student2', password='student123')
student2_profile = UserProfile.objects.get_or_create(user=student2)[0]
student2_profile.user_type = UserType.STUDENT
student2_profile.save()

# 创建课程
courses = [
    {
        'name': 'Python程序设计',
        'description': '本课程介绍Python编程语言的基础知识和高级特性，包括语法、数据结构、函数编程等。',
        'teacher': teacher1,
        'credits': 3,
        'capacity': 50
    },
    {
        'name': 'Web开发基础',
        'description': '学习HTML、CSS和JavaScript的基础知识，掌握前端开发技能。',
        'teacher': teacher1,
        'credits': 4,
        'capacity': 40
    },
    {
        'name': '数据库原理',
        'description': '介绍数据库系统的基本概念、SQL语言、关系数据库设计等内容。',
        'teacher': teacher2,
        'credits': 3,
        'capacity': 60
    },
    {
        'name': '人工智能导论',
        'description': '了解人工智能的基本原理、机器学习算法和应用场景。',
        'teacher': teacher2,
        'credits': 4,
        'capacity': 30
    }
]

created_courses = []
for course_data in courses:
    course = Course.objects.create(**course_data)
    created_courses.append(course)
    print(f'创建课程：{course.name}')

# 为学生创建一些选课记录
Enrollment.objects.create(student=student1, course=created_courses[0])
Enrollment.objects.create(student=student1, course=created_courses[2])
Enrollment.objects.create(student=student2, course=created_courses[1])
Enrollment.objects.create(student=student2, course=created_courses[3])

print('测试数据创建完成！')
print('-' * 50)
print('账户信息：')
print('管理员：admin / admin123')
print('教师1：teacher1 / teacher123')
print('教师2：teacher2 / teacher123')
print('学生1：student1 / student123')
print('学生2：student2 / student123')