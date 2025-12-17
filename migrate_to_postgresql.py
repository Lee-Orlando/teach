#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据迁移脚本：从SQLite迁移到PostgreSQL
使用方法：
1. 确保PostgreSQL服务已启动
2. 创建PostgreSQL数据库和用户
3. 运行此脚本导出数据
4. 修改settings.py中的数据库配置
5. 运行Django迁移创建表结构
6. 再次运行此脚本导入数据
"""

import os
import sys
import json
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.append(str(Path(__file__).resolve().parent))

# 设置DJANGO_SETTINGS_MODULE环境变量
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DjangoProject1.settings')

# 导入Django
import django
django.setup()

from django.db import connection
from django.contrib.auth.models import User
from courses.models import UserProfile, Course, Enrollment, UserType
import argparse

def export_data(output_file='data_backup.json'):
    """导出当前数据到JSON文件"""
    print("开始导出数据...")
    
    # 导出用户数据
    users_data = []
    for user in User.objects.all():
        users_data.append({
            'username': user.username,
            'email': user.email,
            'password': user.password,  # 注意：这里导出的是哈希后的密码
            'first_name': user.first_name,
            'last_name': user.last_name,
            'is_active': user.is_active,
            'is_staff': user.is_staff,
            'is_superuser': user.is_superuser,
        })
    
    # 导出UserProfile数据
    profiles_data = []
    for profile in UserProfile.objects.all():
        profiles_data.append({
            'username': profile.user.username,
            'user_type': profile.user_type,
        })
    
    # 导出课程数据
    courses_data = []
    for course in Course.objects.all():
        courses_data.append({
            'name': course.name,
            'description': course.description,
            'teacher_username': course.teacher.username,
            'credits': course.credits,
            'capacity': course.capacity,
            'views': course.views,
        })
    
    # 导出选课数据
    enrollments_data = []
    for enrollment in Enrollment.objects.all():
        enrollments_data.append({
            'student_username': enrollment.student.username,
            'course_name': enrollment.course.name,
            'enrolled_at': str(enrollment.enrolled_at),
        })
    
    # 保存到JSON文件
    data = {
        'users': users_data,
        'profiles': profiles_data,
        'courses': courses_data,
        'enrollments': enrollments_data,
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"数据已成功导出到 {output_file}")
    print(f"- 用户数量: {len(users_data)}")
    print(f"- 用户档案数量: {len(profiles_data)}")
    print(f"- 课程数量: {len(courses_data)}")
    print(f"- 选课记录数量: {len(enrollments_data)}")

def import_data(input_file='data_backup.json'):
    """从JSON文件导入数据到新数据库"""
    print(f"开始从 {input_file} 导入数据...")
    
    # 读取JSON文件
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 导入用户数据
    print("导入用户数据...")
    username_to_user = {}
    for user_data in data['users']:
        user = User.objects.create(
            username=user_data['username'],
            email=user_data['email'],
            password=user_data['password'],  # 直接使用原哈希密码
            first_name=user_data['first_name'],
            last_name=user_data['last_name'],
            is_active=user_data['is_active'],
            is_staff=user_data['is_staff'],
            is_superuser=user_data['is_superuser'],
        )
        username_to_user[user.username] = user
        print(f"  - 创建用户: {user.username}")
    
    # 导入UserProfile数据
    print("导入用户档案数据...")
    for profile_data in data['profiles']:
        if profile_data['username'] in username_to_user:
            user = username_to_user[profile_data['username']]
            # 使用get_or_create避免重复
            UserProfile.objects.get_or_create(
                user=user,
                defaults={'user_type': profile_data['user_type']}
            )
            print(f"  - 创建档案: {user.username} - {profile_data['user_type']}")
    
    # 导入课程数据
    print("导入课程数据...")
    course_name_to_course = {}
    for course_data in data['courses']:
        if course_data['teacher_username'] in username_to_user:
            teacher = username_to_user[course_data['teacher_username']]
            course = Course.objects.create(
                name=course_data['name'],
                description=course_data['description'],
                teacher=teacher,
                credits=course_data['credits'],
                capacity=course_data['capacity'],
                views=course_data.get('views', 0),
            )
            course_name_to_course[course.name] = course
            print(f"  - 创建课程: {course.name}")
    
    # 导入选课数据
    print("导入选课数据...")
    for enrollment_data in data['enrollments']:
        if enrollment_data['student_username'] in username_to_user and \
           enrollment_data['course_name'] in course_name_to_course:
            student = username_to_user[enrollment_data['student_username']]
            course = course_name_to_course[enrollment_data['course_name']]
            # 使用get_or_create避免重复
            Enrollment.objects.get_or_create(
                student=student,
                course=course,
                defaults={}
            )
            print(f"  - 创建选课: {student.username} -> {course.name}")
    
    print("数据导入完成！")

def create_postgresql_settings():
    """创建PostgreSQL数据库配置示例"""
    print("\n以下是PostgreSQL数据库配置示例，请复制到settings.py中：")
    print("""
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql_psycopg2',
        'NAME': 'django_project_db',      # 数据库名
        'USER': 'django_user',           # 用户名
        'PASSWORD': 'your_password',     # 密码
        'HOST': 'localhost',             # 主机地址
        'PORT': '5432',                  # 端口号
    }
}
    """)
    print("\n请根据实际情况修改数据库名、用户名和密码。")
    print("然后在PostgreSQL中执行以下SQL命令创建数据库和用户：")
    print("""
CREATE DATABASE django_project_db;
CREATE USER django_user WITH ENCRYPTED PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE django_project_db TO django_user;
ALTER USER django_user CREATEDB;
    """)

def main():
    parser = argparse.ArgumentParser(description='Django数据迁移工具')
    parser.add_argument('--export', action='store_true', help='导出数据到JSON文件')
    parser.add_argument('--import', action='store_true', dest='import_data_flag', help='从JSON文件导入数据')
    parser.add_argument('--settings', action='store_true', help='显示PostgreSQL配置示例')
    parser.add_argument('--file', type=str, default='data_backup.json', help='数据文件路径')
    
    args = parser.parse_args()
    
    if args.export:
        export_data(args.file)
    elif args.import_data_flag:
        import_data(args.file)
    elif args.settings:
        create_postgresql_settings()
    else:
        parser.print_help()
        print("\n迁移步骤：")
        print("1. 导出当前数据: python migrate_to_postgresql.py --export")
        print("2. 查看PostgreSQL配置: python migrate_to_postgresql.py --settings")
        print("3. 修改settings.py中的数据库配置")
        print("4. 运行Django迁移: python manage.py migrate")
        print("5. 导入数据: python migrate_to_postgresql.py --import")

if __name__ == '__main__':
    main()
