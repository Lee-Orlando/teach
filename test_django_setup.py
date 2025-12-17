import os
import sys

# 设置Django环境
def setup_django():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DjangoProject1.settings')
    try:
        import django
        django.setup()
        print("Django环境设置成功")
        # 导入URL配置以检查
        from DjangoProject1.urls import urlpatterns
        print(f"URL模式数量: {len(urlpatterns)}")
        # 检查登录URL是否存在
        from django.urls import resolve
        try:
            login_view = resolve('/login/')
            print(f"登录URL解析成功: {login_view.view_name}")
        except Exception as e:
            print(f"登录URL解析失败: {e}")
        return True
    except ImportError as e:
        print(f"导入Django失败: {e}")
        return False
    except Exception as e:
        print(f"Django设置过程中出错: {e}")
        return False

if __name__ == '__main__':
    print("开始测试Django环境...")
    success = setup_django()
    print(f"测试结果: {'成功' if success else '失败'}")
