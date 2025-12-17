import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DjangoProject1.settings')
import django
django.setup()

from django.contrib.auth.models import User

# 设置超级用户密码
user = User.objects.get(username='admin')
user.set_password('admin123')
user.save()
print('超级用户密码已设置为：admin123')