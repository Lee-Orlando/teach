import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DjangoProject1.settings')
import django
django.setup()

from django.contrib.auth.models import User
from courses.models import UserProfile, UserType

# 检查student1账号的用户类型
try:
    user = User.objects.get(username='student1')
    profile = UserProfile.objects.get(user=user)
    print(f'用户名: {user.username}')
    print(f'用户类型: {profile.user_type}')
    print(f'用户类型描述: {profile.get_user_type_display()}')
    print(f'是否是学生: {profile.user_type == UserType.STUDENT}')
    
    # 检查所有用户
    print('\n所有用户及其类型:')
    for profile in UserProfile.objects.all():
        print(f'{profile.user.username}: {profile.get_user_type_display()}')
        
except User.DoesNotExist:
    print('student1用户不存在')
except UserProfile.DoesNotExist:
    print('student1的用户档案不存在')
except Exception as e:
    print(f'查询出错: {e}')