from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.timezone import now

# 用户类型枚举
class UserType(models.TextChoices):
    STUDENT = 'STUDENT', '学生'
    TEACHER = 'TEACHER', '教师'
    ADMINISTRATOR = 'ADMIN', '管理员'

# 用户信息扩展模型
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    user_type = models.CharField(
        max_length=20,
        choices=UserType.choices,
        default=UserType.STUDENT
    )
    
    def __str__(self):
        return f'{self.user.username} - {self.get_user_type_display()}'

# 创建用户时自动创建UserProfile
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()

# 课程模型
class Course(models.Model):
    name = models.CharField(max_length=100, verbose_name='课程名称')
    description = models.TextField(verbose_name='课程描述')
    teacher = models.ForeignKey(User, on_delete=models.CASCADE, related_name='courses_taught', verbose_name='授课教师')
    credits = models.IntegerField(default=3, verbose_name='学分')
    capacity = models.IntegerField(default=50, verbose_name='容量')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    views = models.IntegerField(default=0, verbose_name='浏览次数')  # 添加点击量字段
    cover_image = models.ImageField(upload_to='course_images/covers/%Y/%m/%d/', verbose_name='课程封面图片', blank=True, null=True)
    bottom_image = models.ImageField(upload_to='course_images/bottoms/%Y/%m/%d/', verbose_name='课程底部图片', blank=True, null=True)
    
    def __str__(self):
        return self.name
    
    @property
    def enrolled_count(self):
        return self.enrollments.count()
    
    @property
    def is_full(self):
        return self.enrolled_count >= self.capacity

# 选课关系模型
class Enrollment(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments', verbose_name='学生')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments', verbose_name='课程')
    enrolled_at = models.DateTimeField(auto_now_add=True, verbose_name='选课时间')
    
    class Meta:
        unique_together = ('student', 'course')  # 确保一个学生只能选一门课程一次
    
    def __str__(self):
        return f'{self.student.username} - {self.course.name}'

# 学习空间模型
class LearningSpace(models.Model):
    course = models.OneToOneField(Course, on_delete=models.CASCADE, related_name='learning_space', verbose_name='关联课程')
    name = models.CharField(max_length=100, verbose_name='学习空间名称')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    is_active = models.BooleanField(default=True, verbose_name='是否激活')
    
    def __str__(self):
        return f'{self.name} - {self.course.name}'

# 学习空间留言模型
class SpaceMessage(models.Model):
    learning_space = models.ForeignKey(LearningSpace, on_delete=models.CASCADE, related_name='messages', verbose_name='学习空间')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='space_messages', verbose_name='发送者')
    content = models.TextField(verbose_name='留言内容')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='发送时间')
    
    def __str__(self):
        return f'{self.user.username} 在 {self.created_at} 发送的留言'
