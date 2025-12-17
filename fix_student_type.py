import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DjangoProject1.settings')
import django
django.setup()

from django.contrib.auth.models import User
from courses.models import UserProfile, UserType

# 修复student1和student2的用户类型
try:
    # 修复student1
    user1 = User.objects.get(username='student1')
    profile1 = UserProfile.objects.get(user=user1)
    profile1.user_type = UserType.STUDENT  # 设置为正确的学生类型
    profile1.save()
    print(f'student1 用户类型已修复为: {profile1.get_user_type_display()}')
    
    # 修复student2
    user2 = User.objects.get(username='student2')
    profile2 = UserProfile.objects.get(user=user2)
    profile2.user_type = UserType.STUDENT  # 设置为正确的学生类型
    profile2.save()
    print(f'student2 用户类型已修复为: {profile2.get_user_type_display()}')
    
    # 验证修复结果
    print('\n验证修复结果:')
    print(f'student1 是学生: {profile1.user_type == UserType.STUDENT}')
    print(f'student2 是学生: {profile2.user_type == UserType.STUDENT}')
    
except Exception as e:
    print(f'修复出错: {e}')