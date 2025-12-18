from django.contrib.auth.models import User
from courses.models import UserProfile, UserType

# Create a new test teacher user with a unique username
username = 'test_teacher_2'
password = 'password123'

# Check if user already exists
if not User.objects.filter(username=username).exists():
    # Create user
    user = User.objects.create_user(username=username, password=password)
    user.first_name = 'Test'
    user.last_name = 'Teacher 2'
    user.email = 'test.teacher2@example.com'
    user.save()
    
    # Create user profile if it doesn't exist
    if not UserProfile.objects.filter(user=user).exists():
        profile = UserProfile.objects.create(user=user, user_type=UserType.TEACHER)
        profile.save()
        print(f'Test teacher account {username} created successfully!')
    else:
        print(f'User profile already exists for {username}')
else:
    print(f'User {username} already exists')