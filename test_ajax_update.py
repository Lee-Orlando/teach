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
    if schedule_response.status_code == 200:
        print('✓ Successfully accessed teacher schedule page!')
        
        # Test AJAX update functionality
        print('\nTesting AJAX update functionality...')
        
        # Test data for update
        test_data = {
            'weekday': 'monday',
            'time_slot': '1',  # Assuming time slot with id 1 exists
            'status': 'CLASS',
            'color': '#FF0000',  # Red
            'note': 'Test class'
        }
        
        # Send POST request to update schedule
        update_response = c.post('/teacher/schedule/update/', data=test_data)
        print(f'AJAX update response status code: {update_response.status_code}')
        print(f'AJAX update response content: {update_response.content.decode("utf-8")}')
        
        if update_response.status_code == 200:
            print('✓ AJAX update request successful!')
            
            # Verify the update by checking the database
            from courses.models import TeacherSchedule, TimeSlot
            
            try:
                time_slot = TimeSlot.objects.get(id=test_data['time_slot'])
                schedule = TeacherSchedule.objects.get(
                    teacher__username=username,
                    weekday=test_data['weekday'],
                    time_slot=time_slot
                )
                
                print('\nVerifying database update...')
                print(f'Schedule record found: {schedule}')
                print(f'Status: {schedule.status}')
                print(f'Color: {schedule.color}')
                print(f'Note: {schedule.note}')
                
                # Check if values match
                if (schedule.status == test_data['status'] and 
                    schedule.color == test_data['color'] and 
                    schedule.note == test_data['note']):
                    print('✓ Database update successful! All values match.')
                else:
                    print('✗ Database update failed! Values do not match.')
                    
            except TimeSlot.DoesNotExist:
                print(f'✗ Time slot with id {test_data["time_slot"]} does not exist.')
            except TeacherSchedule.DoesNotExist:
                print('✗ Schedule record was not created in the database.')
        else:
            print('✗ AJAX update request failed!')
            
    else:
        print(f'✗ Failed to access schedule page. Status code: {schedule_response.status_code}')
        print(f'Redirect URL: {schedule_response.url}' if hasattr(schedule_response, 'url') else '')
        
else:
    print(f'✗ Login failed for {username}')
    print('Please check the username and password.')
