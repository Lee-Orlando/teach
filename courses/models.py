from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.timezone import now

# 时间段类型枚举
class TimeSlot(models.Model):
    name = models.CharField(max_length=20, verbose_name='时间段名称')
    start_time = models.TimeField(verbose_name='开始时间')
    end_time = models.TimeField(verbose_name='结束时间')
    order = models.IntegerField(default=0, verbose_name='排序')
    
    def __str__(self):
        return f'{self.name} ({self.start_time.strftime("%H:%M")}-{self.end_time.strftime("%H:%M")})'
    
    class Meta:
        ordering = ['order']
        verbose_name = '时间段'
        verbose_name_plural = '时间段'

# 星期枚举
class Weekday(models.TextChoices):
    MONDAY = 'MONDAY', '周一'
    TUESDAY = 'TUESDAY', '周二'
    WEDNESDAY = 'WEDNESDAY', '周三'
    THURSDAY = 'THURSDAY', '周四'
    FRIDAY = 'FRIDAY', '周五'
    SATURDAY = 'SATURDAY', '周六'
    SUNDAY = 'SUNDAY', '周日'

# 课表状态枚举
class ScheduleStatus(models.TextChoices):
    FREE = 'FREE', '空闲'
    CLASS = 'CLASS', '上课'
    PREPARATION = 'PREPARATION', '备课'
    MEETING = 'MEETING', '会议'
    OTHER = 'OTHER', '其他'

# 颜色常量
class ScheduleColor(models.TextChoices):
    GREEN = '#4CAF50', '绿色（空闲）'
    RED = '#F44336', '红色（上课）'
    BLUE = '#2196F3', '蓝色（备课）'
    YELLOW = '#FFC107', '黄色（会议）'
    GRAY = '#9E9E9E', '灰色（其他）'
    WHITE = '#FFFFFF', '白色（默认）'

# 用户类型枚举
class UserType(models.TextChoices):
    STUDENT = 'STUDENT', '学生'
    TEACHER = 'TEACHER', '教师'
    ADMINISTRATOR = 'ADMIN', '管理员'

# 课程审核状态枚举
class CourseStatus(models.TextChoices):
    PENDING = 'PENDING', '待审核'
    APPROVED = 'APPROVED', '已通过'
    REJECTED = 'REJECTED', '已拒绝'

# 教师课表记录模型
class TeacherSchedule(models.Model):
    teacher = models.ForeignKey(User, on_delete=models.CASCADE, related_name='schedule', verbose_name='教师')
    weekday = models.CharField(
        max_length=10,
        choices=Weekday.choices,
        verbose_name='星期'
    )
    time_slot = models.ForeignKey(TimeSlot, on_delete=models.CASCADE, verbose_name='时间段')
    status = models.CharField(
        max_length=20,
        choices=ScheduleStatus.choices,
        default=ScheduleStatus.FREE,
        verbose_name='状态'
    )
    color = models.CharField(
        max_length=7,
        choices=ScheduleColor.choices,
        default=ScheduleColor.WHITE,
        verbose_name='颜色'
    )
    note = models.CharField(max_length=100, blank=True, null=True, verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    def __str__(self):
        return f'{self.teacher.username} - {self.get_weekday_display()} {self.time_slot.name} ({self.get_status_display()})'
    
    class Meta:
        unique_together = ('teacher', 'weekday', 'time_slot')
        verbose_name = '教师课表'
        verbose_name_plural = '教师课表'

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

# 初始化默认时间段
@receiver(post_save, sender=User)
def create_default_time_slots(sender, **kwargs):
    if TimeSlot.objects.count() == 0:
        default_time_slots = [
            {'name': '第1节', 'start_time': '08:00', 'end_time': '08:50', 'order': 1},
            {'name': '第2节', 'start_time': '08:55', 'end_time': '09:45', 'order': 2},
            {'name': '第3节', 'start_time': '10:05', 'end_time': '10:55', 'order': 3},
            {'name': '第4节', 'start_time': '11:00', 'end_time': '11:50', 'order': 4},
            {'name': '第5节', 'start_time': '14:00', 'end_time': '14:50', 'order': 5},
            {'name': '第6节', 'start_time': '14:55', 'end_time': '15:45', 'order': 6},
            {'name': '第7节', 'start_time': '16:05', 'end_time': '16:55', 'order': 7},
            {'name': '第8节', 'start_time': '17:00', 'end_time': '17:50', 'order': 8},
            {'name': '晚1节', 'start_time': '19:00', 'end_time': '19:50', 'order': 9},
            {'name': '晚2节', 'start_time': '19:55', 'end_time': '20:45', 'order': 10},
        ]
        for slot_data in default_time_slots:
            TimeSlot.objects.create(**slot_data)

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
    course_video = models.FileField(upload_to='course_videos/%Y/%m/%d/', verbose_name='课程视频', blank=True, null=True)
    # 审核状态
    status = models.CharField(
        max_length=10,
        choices=CourseStatus.choices,
        default=CourseStatus.PENDING,
        verbose_name='审核状态'
    )
    # 上架状态
    is_published = models.BooleanField(
        default=False,
        verbose_name='是否上架'
    )
    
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
