import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DjangoProject1.settings')
import django
django.setup()

from courses.models import UserProfile, UserType
from django.contrib.auth.models import User

# 设置超级用户为管理员
user = User.objects.get(username='admin')
profile, created = UserProfile.objects.get_or_create(user=user)
profile.user_type = UserType.ADMINISTRATOR
profile.save()
print('超级用户已设置为管理员类型')