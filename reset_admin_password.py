import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DjangoProject1.settings')
import django
django.setup()

from django.contrib.auth.models import User

# 重置管理员密码
try:
    user = User.objects.get(username='admin')
    user.set_password('admin123')
    user.save()
    print('管理员密码已重置为: admin123')
except User.DoesNotExist:
    print('管理员用户不存在')
except Exception as e:
    print(f'重置密码时出错: {e}')