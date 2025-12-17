from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from .forms import CustomUserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.contrib.auth.models import User
from .models import UserProfile, UserType, Course, Enrollment, LearningSpace, SpaceMessage
from django.db import IntegrityError
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

# 登录页面视图
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                # 获取用户选择的角色
                selected_role = request.POST.get('role', '').upper() or request.GET.get('role', '').upper()
                
                # 验证角色匹配
                if selected_role:
                    if selected_role == 'ADMIN' and user.profile.user_type != UserType.ADMINISTRATOR:
                        messages.error(request, '该账号不是管理员账号')
                        return render(request, 'courses/login.html', {'form': form})
                    elif selected_role == 'TEACHER' and user.profile.user_type != UserType.TEACHER:
                        messages.error(request, '该账号不是教师账号')
                        return render(request, 'courses/login.html', {'form': form})
                    elif selected_role == 'STUDENT' and user.profile.user_type != UserType.STUDENT:
                        messages.error(request, '该账号不是学生账号')
                        return render(request, 'courses/login.html', {'form': form})
                
                login(request, user)
                # 根据用户类型重定向到不同页面
                if user.profile.user_type == UserType.ADMINISTRATOR:
                    return redirect('admin_dashboard')  # 名称不变，但URL已更新为administrator/dashboard/
                elif user.profile.user_type == UserType.TEACHER:
                    return redirect('teacher_dashboard')
                else:
                    return redirect('student_dashboard')
        messages.error(request, '用户名或密码错误')
    else:
        form = AuthenticationForm()
    return render(request, 'courses/login.html', {'form': form})

# 注册页面视图
def register_view(request, user_type):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # 将小写的user_type转换为大写以匹配枚举值
            if user_type == 'student':
                user_type = UserType.STUDENT
            elif user_type == 'teacher':
                user_type = UserType.TEACHER
            elif user_type == 'admin':
                user_type = UserType.ADMINISTRATOR
            
            # 设置用户类型
            user.profile.user_type = user_type
            user.profile.save()
            # 自动登录
            login(request, user)
            messages.success(request, '注册成功！')
            if user_type == UserType.ADMINISTRATOR:
                return redirect('admin_dashboard')  # 名称不变，但URL已更新为administrator/dashboard/
            elif user_type == UserType.TEACHER:
                return redirect('teacher_dashboard')
            else:
                return redirect('student_dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'courses/register.html', {'form': form, 'user_type': user_type})

# 注销视图
def logout_view(request):
    logout(request)
    return redirect('login')

# 首页视图 - 只展示点击量前十的课程
def home_view(request):
    # 获取点击量前十的课程
    top_viewed_courses = Course.objects.order_by('-views')[:10]
    
    return render(request, 'courses/home.html', {
        'top_viewed_courses': top_viewed_courses
    })

# 课程列表视图 - 展示所有课程（支持分页和排序）
def courses_list(request):
    # 获取排序参数，默认为按创建时间倒序
    sort_by = request.GET.get('sort', 'created_at')
    
    # 根据排序参数确定排序方式
    if sort_by == 'popularity':
        # 按选课人数降序排序
        courses = Course.objects.annotate(enrolled_count=Count('enrollments')).order_by('-enrolled_count')
    elif sort_by == 'views':
        # 按点击量降序排序
        courses = Course.objects.order_by('-views')
    elif sort_by == 'newest':
        # 按创建时间降序排序（最新的在前）
        courses = Course.objects.order_by('-created_at')
    elif sort_by == 'name':
        # 按课程名称字母排序
        courses = Course.objects.order_by('name')
    else:
        # 默认按创建时间降序排序
        courses = Course.objects.order_by('-created_at')
    
    # 添加分页功能，每页显示10条
    paginator = Paginator(courses, 10)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    # 获取用户已选课程ID列表（如果用户已登录且是学生）
    enrolled_course_ids = []
    if request.user.is_authenticated and request.user.profile.user_type == UserType.STUDENT:
        enrolled_course_ids = list(request.user.enrollments.values_list('course_id', flat=True))
    
    return render(request, 'courses/courses_list.html', {
        'courses': page_obj,
        'page_obj': page_obj,
        'sort_by': sort_by,
        'enrolled_course_ids': enrolled_course_ids
    })

# 导入已移至文件顶部

# 学生仪表板视图
@login_required
def student_dashboard(request):
    if request.user.profile.user_type != UserType.STUDENT:
        return redirect('home')
    # 获取学生已选课程
    enrollments = request.user.enrollments.all()
    # 获取可选课程（排除已选的）
    available_courses = Course.objects.exclude(
        enrollments__student=request.user
    ).all()
    # 在Python中过滤已满的课程
    available_courses = [course for course in available_courses if not course.is_full]
    return render(request, 'courses/student_dashboard.html', {
        'enrollments': enrollments,
        'available_courses': available_courses
    })

# 教师仪表板视图
@login_required
def teacher_dashboard(request):
    if request.user.profile.user_type != UserType.TEACHER:
        return redirect('home')
    # 获取教师教授的课程
    courses = request.user.courses_taught.all()
    return render(request, 'courses/teacher_dashboard.html', {'courses': courses})

# 管理员仪表板视图
@login_required
def admin_dashboard(request):
    if request.user.profile.user_type != UserType.ADMINISTRATOR:
        return redirect('home')
    # 获取所有用户、课程和选课信息
    users = User.objects.all()
    courses = Course.objects.all()
    enrollments = Enrollment.objects.all()
    return render(request, 'courses/admin_dashboard.html', {
        'users': users,
        'courses': courses,
        'enrollments': enrollments,
        'total_students': User.objects.filter(profile__user_type=UserType.STUDENT).count(),
        'total_teachers': User.objects.filter(profile__user_type=UserType.TEACHER).count(),
        'total_courses': courses.count(),
        'total_enrollments': enrollments.count()
    })

# 管理员课程点击量管理页面
@login_required
def admin_manage_views(request):
    # 检查用户是否为管理员
    if request.user.profile.user_type != UserType.ADMINISTRATOR:
        messages.error(request, '您没有权限访问此页面')
        return redirect('home')
    
    # 获取搜索参数
    search_query = request.GET.get('search', '').strip()
    
    # 查询课程
    if search_query:
        courses = Course.objects.filter(name__icontains=search_query).order_by('name')
    else:
        courses = Course.objects.all().order_by('name')
    
    # 分页
    paginator = Paginator(courses, 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'courses': page_obj,
        'page_obj': page_obj,
        'search_query': search_query
    }
    return render(request, 'courses/admin_manage_views.html', context)

# 修改课程点击量
@login_required
def edit_course_views(request):
    # 检查用户是否为管理员
    if request.user.profile.user_type != UserType.ADMINISTRATOR:
        messages.error(request, '您没有权限执行此操作')
        return redirect('home')
    
    if request.method == 'POST':
        course_id = request.POST.get('course_id')
        new_views = request.POST.get('new_views')
        
        try:
            course = Course.objects.get(id=course_id)
            # 验证新点击量是否为非负整数
            if new_views.isdigit() and int(new_views) >= 0:
                course.views = int(new_views)
                course.save()
                messages.success(request, f'已成功将课程「{course.name}」的点击量修改为 {new_views}')
            else:
                messages.error(request, '请输入有效的非负整数点击量')
        except Course.DoesNotExist:
            messages.error(request, '课程不存在')
        except Exception as e:
            messages.error(request, f'修改失败: {str(e)}')
    
    return redirect('admin_manage_views')

# 重置课程点击量为0
@login_required
def reset_course_views(request, course_id):
    # 检查用户是否为管理员
    if request.user.profile.user_type != UserType.ADMINISTRATOR:
        messages.error(request, '您没有权限执行此操作')
        return redirect('home')
    
    try:
        course = Course.objects.get(id=course_id)
        course.views = 0
        course.save()
        messages.success(request, f'已成功将课程「{course.name}」的点击量重置为0')
    except Course.DoesNotExist:
        messages.error(request, '课程不存在')
    except Exception as e:
        messages.error(request, f'重置失败: {str(e)}')
    
    return redirect('admin_manage_views')

# 学生选课视图
@login_required
def enroll_course(request, course_id):
    if request.user.profile.user_type != UserType.STUDENT:
        return redirect('home')
    course = get_object_or_404(Course, id=course_id)
    try:
        Enrollment.objects.create(student=request.user, course=course)
        messages.success(request, f'成功选报课程：{course.name}')
    except IntegrityError:
        messages.error(request, '您已经选过这门课程')
    except Exception as e:
        messages.error(request, f'选课失败：{str(e)}')
    return redirect('student_dashboard')

# 学生退课视图
@login_required
def drop_course(request, course_id):
    if request.user.profile.user_type != UserType.STUDENT:
        return redirect('home')
    enrollment = get_object_or_404(Enrollment, student=request.user, course_id=course_id)
    enrollment.delete()
    messages.success(request, '成功退课')
    return redirect('student_dashboard')

# 教师和管理员创建课程视图
@login_required
def create_course(request):
    # 允许教师和管理员创建课程
    if request.user.profile.user_type not in [UserType.TEACHER, UserType.ADMINISTRATOR]:
        return redirect('home')
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        credits = int(request.POST.get('credits', 3))
        capacity = int(request.POST.get('capacity', 50))
        # 获取图片文件
        cover_image = request.FILES.get('cover_image')
        bottom_image = request.FILES.get('bottom_image')
        
        course = Course.objects.create(
            name=name,
            description=description,
            teacher=request.user,
            credits=credits,
            capacity=capacity,
            cover_image=cover_image,
            bottom_image=bottom_image
        )
        messages.success(request, f'成功创建课程：{course.name}')
        # 根据用户类型重定向到正确的仪表板
        if request.user.profile.user_type == UserType.ADMINISTRATOR:
            return redirect('admin_dashboard')
        else:
            return redirect('teacher_dashboard')
    return render(request, 'courses/create_course.html')

# 教师编辑课程视图
@login_required
def edit_course(request, course_id):
    if request.user.profile.user_type != UserType.TEACHER:
        return redirect('home')
    course = get_object_or_404(Course, id=course_id, teacher=request.user)
    if request.method == 'POST':
        course.name = request.POST.get('name')
        course.description = request.POST.get('description')
        course.credits = int(request.POST.get('credits', 3))
        course.capacity = int(request.POST.get('capacity', 50))
        # 处理图片更新
        if 'cover_image' in request.FILES:
            course.cover_image = request.FILES['cover_image']
        if 'bottom_image' in request.FILES:
            course.bottom_image = request.FILES['bottom_image']
        course.save()
        messages.success(request, f'成功更新课程：{course.name}')
        return redirect('teacher_dashboard')
    return render(request, 'courses/edit_course.html', {'course': course})

# 教师删除课程视图
@login_required
def delete_course(request, course_id):
    if request.user.profile.user_type != UserType.TEACHER:
        return redirect('home')
    course = get_object_or_404(Course, id=course_id, teacher=request.user)
    if request.method == 'POST':
        course_name = course.name
        course.delete()
        messages.success(request, f'成功删除课程：{course_name}')
    return redirect('teacher_dashboard')

# 课程详情视图
@login_required
def course_detail(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    # 增加点击量计数（每次访问详情页增加1）
    course.views += 1
    course.save()
    # 计算已选人数和是否已满
    enrolled_count = course.enrollments.count()
    is_full = enrolled_count >= course.capacity
    # 只有已登录且是教师的用户才能查看学生列表
    enrolled_students = course.enrollments.all() if request.user.is_authenticated and request.user.profile.user_type == UserType.TEACHER else None
    # 只有已登录用户才能检查是否已选课
    is_enrolled = course.enrollments.filter(student=request.user).exists() if request.user.is_authenticated else False
    return render(request, 'courses/course_detail.html', {
        'course': course,
        'enrolled_count': enrolled_count,
        'is_full': is_full,
        'enrolled_students': enrolled_students,
        'is_enrolled': is_enrolled
    })

# 创建学习空间视图
@login_required
def create_learning_space(request, course_id):
    # 只有教师才能创建学习空间
    if request.user.profile.user_type != UserType.TEACHER:
        return redirect('home')
    
    # 获取课程，确保是该教师的课程
    course = get_object_or_404(Course, id=course_id, teacher=request.user)
    
    # 检查是否已经存在学习空间
    existing_space = LearningSpace.objects.filter(course=course).first()
    if existing_space:
        # 如果已存在，直接重定向到学习空间管理页面
        messages.info(request, '该课程已经有学习空间')
        return redirect('manage_learning_space', space_id=existing_space.id)
    
    if request.method == 'POST':
        # 创建新的学习空间
        space = LearningSpace.objects.create(
            course=course,
            name=request.POST.get('name', f'{course.name} 学习空间'),
            is_active=True
        )
        messages.success(request, '学习空间创建成功')
        return redirect('manage_learning_space', space_id=space.id)
    
    # GET请求显示创建表单
    return render(request, 'courses/create_learning_space.html', {'course': course})

# 学习空间管理视图
@login_required
def manage_learning_space(request, space_id):
    # 只有教师才能管理学习空间
    if request.user.profile.user_type != UserType.TEACHER:
        return redirect('home')
    
    # 获取学习空间，确保关联的课程是该教师的
    space = get_object_or_404(LearningSpace, id=space_id)
    
    # 验证教师权限
    if space.course.teacher != request.user:
        messages.error(request, '您没有权限管理此学习空间')
        return redirect('teacher_dashboard')
    
    if request.method == 'POST':
        # 更新学习空间信息
        space.name = request.POST.get('name', space.name)
        space.is_active = 'is_active' in request.POST
        space.save()
        messages.success(request, '学习空间信息已更新')
    
    return render(request, 'courses/manage_learning_space.html', {'space': space})

# 学习空间留言板视图 - 显示空间和留言，允许发送新留言
@login_required
def learning_space_view(request, space_id):
    # 获取学习空间
    space = get_object_or_404(LearningSpace, id=space_id, is_active=True)
    
    # 检查用户权限：课程的教师、学生或管理员可以访问
    is_admin = request.user.profile.user_type == UserType.ADMINISTRATOR
    is_teacher = request.user == space.course.teacher
    is_student = space.course.enrollments.filter(student=request.user).exists()
    
    if not (is_admin or is_teacher or is_student):
        messages.error(request, '您没有权限访问此学习空间')
        return redirect('courses_list')
    
    # 获取留言列表（按时间倒序）
    messages_list = space.messages.order_by('-created_at')
    
    # 处理新留言
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            # 限制留言内容长度
            if len(content) > 1000:
                messages.error(request, '留言内容不能超过1000个字符')
            else:
                SpaceMessage.objects.create(
                    learning_space=space,
                    user=request.user,
                    content=content
                )
                messages.success(request, '留言发送成功')
                return redirect('learning_space_view', space_id=space_id)
        else:
            messages.error(request, '留言内容不能为空')
    
    return render(request, 'courses/learning_space_view.html', {
        'space': space,
        'messages': messages_list,
        'is_admin': is_admin,
        'is_teacher': is_teacher,
        'is_student': is_student
    })

# 删除留言视图
@login_required
def delete_space_message(request, message_id):
    message = get_object_or_404(SpaceMessage, id=message_id)
    space_id = message.learning_space.id
    
    # 只有留言作者、课程教师或管理员可以删除留言
    is_admin = request.user.profile.user_type == UserType.ADMINISTRATOR
    is_teacher = request.user == message.learning_space.course.teacher
    is_author = request.user == message.user
    
    if not (is_admin or is_teacher or is_author):
        messages.error(request, '您没有权限删除此留言')
    else:
        message.delete()
        messages.success(request, '留言已成功删除')
    
    return redirect('learning_space_view', space_id=space_id)

