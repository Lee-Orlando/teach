import os
import sys
import django
from random import randint, choice
from datetime import datetime

# 设置Django环境
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DjangoProject1.settings')
django.setup()

# 导入必要的模型
from courses.models import Course, User, UserProfile
from courses.models import UserType

def create_test_courses(count=20):
    """创建指定数量的测试课程"""
    # 确保有教师用户存在
    teachers = User.objects.filter(profile__user_type=UserType.TEACHER)
    if not teachers.exists():
        # 创建一个测试教师用户
        teacher = User.objects.create_user(username='test_teacher', password='123456')
        UserProfile.objects.create(user=teacher, user_type=UserType.TEACHER)
        teachers = [teacher]
    else:
        teachers = list(teachers)
    
    # 课程主题列表
    subjects = [
        '计算机科学基础', '高等数学', '数据结构与算法', '数据库系统', '操作系统',
        '计算机网络', '人工智能', '机器学习', '深度学习', '自然语言处理',
        '软件工程', 'Web开发', '移动应用开发', '云计算', '大数据分析',
        '计算机图形学', '信息安全', '密码学', '计算机体系结构', '编译原理',
        '离散数学', '概率统计', '线性代数', '量子计算', '区块链技术'
    ]
    
    # 创建课程
    created_count = 0
    for i in range(count):
        subject = subjects[i % len(subjects)]
        course_name = f"{subject} - 课程{i+1}"
        
        # 检查课程是否已存在
        if Course.objects.filter(name=course_name).exists():
            print(f"课程 '{course_name}' 已存在，跳过创建。")
            continue
        
        # 创建课程
        course = Course.objects.create(
            name=course_name,
            teacher=choice(teachers),
            description=f"这是一门关于{subject}的测试课程，包含丰富的学习资源和实践项目。",
            credits=randint(1, 4),
            capacity=randint(30, 120),
            views=randint(0, 500),  # 随机设置点击量
            created_at=datetime.now()
        )
        
        created_count += 1
        print(f"创建课程 {created_count}/{count}: {course_name}")
    
    print(f"\n成功创建 {created_count} 个测试课程。")
    
    # 显示点击量最高的10个课程
    print("\n点击量最高的10个课程：")
    top_courses = Course.objects.order_by('-views')[:10]
    for idx, course in enumerate(top_courses, 1):
        print(f"{idx}. {course.name} - 点击量: {course.views} - 教师: {course.teacher.username}")

if __name__ == "__main__":
    create_test_courses(20)
