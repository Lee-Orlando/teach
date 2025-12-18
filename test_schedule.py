from django.test import Client
import sys
import os

# Set up Django environment with correct settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DjangoProject1.settings')
import django
django.setup()

# Create test client
c = Client()

# Login credentials
username = 'test_teacher_2'
password = 'password123'

# Test login
print(f'Testing login for {username}...')
login_response = c.login(username=username, password=password)

if login_response:
    print('✓ Login successful!')
    
    # Test accessing teacher schedule page
    print('\nTesting access to teacher schedule page...')
    schedule_response = c.get('/teacher/schedule/')
    print(f'Response status code: {schedule_response.status_code}')
    
    if schedule_response.status_code == 200:
        print('✓ Successfully accessed teacher schedule page!')
        
        # Preview response content
        content = schedule_response.content.decode('utf-8')
        print('\nResponse content preview:')
        print(content[:1200] + '...' if len(content) > 1200 else content)
        
        # Check if the schedule table is present
        if 'schedule-table' in content:
            print('\n✓ Schedule table found in the page!')
        else:
            print('\n✗ Schedule table not found in the page.')
            
        # Check if JavaScript functionality is present
        if 'update_schedule' in content or 'fetch(' in content or '$.ajax(' in content:
            print('✓ AJAX update functionality found in the page!')
        else:
            print('✗ AJAX update functionality not found in the page.')
            
        # Check for key elements
        key_elements = {
            'color-picker': 'color-picker' in content,
            'status-selector': 'status-selector' in content,
            'schedule-cell': 'schedule-cell' in content,
            'weekday-data': 'data-weekday' in content,
            'time-slot-data': 'data-time-slot' in content
        }
        
        print('\nKey elements check:')
        for element, found in key_elements.items():
            print(f'✓ {element} found' if found else f'✗ {element} not found')
            
    else:
        print(f'✗ Failed to access schedule page. Status code: {schedule_response.status_code}')
        print(f'Redirect URL: {schedule_response.url}' if hasattr(schedule_response, 'url') else '')
        
else:
    print(f'✗ Login failed for {username}')
    print('Please check the username and password.')
