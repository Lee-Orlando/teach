import os
import sys
import django

# 设置Django环境
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DjangoProject1.settings')
django.setup()

from django.test import TestCase, Client
from django.contrib.auth.models import User
from courses.models import UserProfile, UserType, Course, CourseStatus
from django.urls import reverse

class CourseApprovalTestCase(TestCase):
    def setUp(self):
        """设置测试环境"""
        self.client = Client()
        
        # 创建管理员用户
        self.admin_user = User.objects.create_user(username='admin', password='admin')
        self.admin_user.profile.user_type = UserType.ADMINISTRATOR
        self.admin_user.profile.save()
        
        # 创建教师用户
        self.teacher_user = User.objects.create_user(username='teacher', password='teacher')
        self.teacher_user.profile.user_type = UserType.TEACHER
        self.teacher_user.profile.save()
        
        # 创建学生用户
        self.student_user = User.objects.create_user(username='student', password='student')
        self.student_user.profile.user_type = UserType.STUDENT
        self.student_user.profile.save()
    
    def test_course_creation_status(self):
        """测试课程创建后默认为待审核状态"""
        self.client.login(username='teacher', password='teacher')
        
        # 创建课程
        response = self.client.post(reverse('create_course'), {
            'name': '测试课程',
            'description': '测试课程描述',
            'credits': 3,
            'capacity': 50
        })
        
        # 验证课程创建成功
        self.assertEqual(response.status_code, 302)  # 重定向
        
        # 获取创建的课程
        course = Course.objects.get(name='测试课程')
        
        # 验证课程状态为待审核
        self.assertEqual(course.status, CourseStatus.PENDING)
        self.assertEqual(course.is_published, False)
        
        print("✓ 测试通过: 课程创建后默认为待审核状态")
    
    def test_admin_approve_course(self):
        """测试管理员可以通过审核课程"""
        # 创建课程
        course = Course.objects.create(
            name='测试课程',
            description='测试课程描述',
            teacher=self.teacher_user,
            credits=3,
            capacity=50
        )
        
        self.client.login(username='admin', password='admin')
        
        # 批准课程
        response = self.client.get(reverse('approve_course', args=[course.id]))
        
        # 验证重定向
        self.assertEqual(response.status_code, 302)
        
        # 刷新课程数据
        course.refresh_from_db()
        
        # 验证课程状态已更新为已通过
        self.assertEqual(course.status, CourseStatus.APPROVED)
        
        print("✓ 测试通过: 管理员可以通过审核课程")
    
    def test_admin_reject_course(self):
        """测试管理员可以拒绝审核课程"""
        # 创建课程
        course = Course.objects.create(
            name='测试课程',
            description='测试课程描述',
            teacher=self.teacher_user,
            credits=3,
            capacity=50
        )
        
        self.client.login(username='admin', password='admin')
        
        # 拒绝课程
        response = self.client.get(reverse('reject_course', args=[course.id]))
        
        # 验证重定向
        self.assertEqual(response.status_code, 302)
        
        # 刷新课程数据
        course.refresh_from_db()
        
        # 验证课程状态已更新为已拒绝
        self.assertEqual(course.status, CourseStatus.REJECTED)
        
        print("✓ 测试通过: 管理员可以拒绝审核课程")
    
    def test_teacher_publish_course(self):
        """测试教师可以上架已通过审核的课程"""
        # 创建课程并设置为已通过审核
        course = Course.objects.create(
            name='测试课程',
            description='测试课程描述',
            teacher=self.teacher_user,
            credits=3,
            capacity=50,
            status=CourseStatus.APPROVED
        )
        
        self.client.login(username='teacher', password='teacher')
        
        # 上架课程
        response = self.client.get(reverse('publish_course', args=[course.id]))
        
        # 验证重定向
        self.assertEqual(response.status_code, 302)
        
        # 刷新课程数据
        course.refresh_from_db()
        
        # 验证课程已上架
        self.assertEqual(course.is_published, True)
        
        print("✓ 测试通过: 教师可以上架已通过审核的课程")
    
    def test_teacher_unpublish_course(self):
        """测试教师可以下架已上架的课程"""
        # 创建课程并设置为已通过审核和已上架
        course = Course.objects.create(
            name='测试课程',
            description='测试课程描述',
            teacher=self.teacher_user,
            credits=3,
            capacity=50,
            status=CourseStatus.APPROVED,
            is_published=True
        )
        
        self.client.login(username='teacher', password='teacher')
        
        # 下架课程
        response = self.client.get(reverse('unpublish_course', args=[course.id]))
        
        # 验证重定向
        self.assertEqual(response.status_code, 302)
        
        # 刷新课程数据
        course.refresh_from_db()
        
        # 验证课程已下架
        self.assertEqual(course.is_published, False)
        
        print("✓ 测试通过: 教师可以下架已上架的课程")
    
    def test_unapproved_course_cannot_be_published(self):
        """测试未通过审核的课程无法上架"""
        # 创建课程并设置为待审核
        course = Course.objects.create(
            name='测试课程',
            description='测试课程描述',
            teacher=self.teacher_user,
            credits=3,
            capacity=50,
            status=CourseStatus.PENDING
        )
        
        self.client.login(username='teacher', password='teacher')
        
        # 尝试上架课程
        response = self.client.get(reverse('publish_course', args=[course.id]))
        
        # 验证重定向
        self.assertEqual(response.status_code, 302)
        
        # 刷新课程数据
        course.refresh_from_db()
        
        # 验证课程仍未上架
        self.assertEqual(course.is_published, False)
        
        print("✓ 测试通过: 未通过审核的课程无法上架")
    
    def test_only_published_courses_in_course_list(self):
        """测试课程列表只显示已上架的课程"""
        # 创建三个课程
        # 课程1: 已通过审核且已上架
        course1 = Course.objects.create(
            name='已上架课程',
            description='已上架课程描述',
            teacher=self.teacher_user,
            credits=3,
            capacity=50,
            status=CourseStatus.APPROVED,
            is_published=True
        )
        
        # 课程2: 已通过审核但未上架
        course2 = Course.objects.create(
            name='未上架课程',
            description='未上架课程描述',
            teacher=self.teacher_user,
            credits=3,
            capacity=50,
            status=CourseStatus.APPROVED,
            is_published=False
        )
        
        # 课程3: 待审核
        course3 = Course.objects.create(
            name='待审核课程',
            description='待审核课程描述',
            teacher=self.teacher_user,
            credits=3,
            capacity=50,
            status=CourseStatus.PENDING
        )
        
        # 访问课程列表
        response = self.client.get(reverse('courses_list'))
        
        # 验证状态码
        self.assertEqual(response.status_code, 200)
        
        # 验证只有已上架的课程出现在页面中
        self.assertContains(response, '已上架课程')
        self.assertNotContains(response, '未上架课程')
        self.assertNotContains(response, '待审核课程')
        
        print("✓ 测试通过: 课程列表只显示已上架的课程")

if __name__ == '__main__':
    print("开始测试课程审核和上架功能...")
    print("=" * 50)
    
    # 运行测试
    test_case = CourseApprovalTestCase()
    test_case.setUp()
    
    try:
        test_case.test_course_creation_status()
        test_case.test_admin_approve_course()
        test_case.test_admin_reject_course()
        test_case.test_teacher_publish_course()
        test_case.test_teacher_unpublish_course()
        test_case.test_unapproved_course_cannot_be_published()
        test_case.test_only_published_courses_in_course_list()
        
        print("=" * 50)
        print("🎉 所有测试通过！课程审核和上架功能正常工作。")
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
