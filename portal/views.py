import csv
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import IntegrityError
from django.http import HttpResponse
from django.core.validators import EmailValidator
from django.core.exceptions import ValidationError
from core.models import Student, Course, Task

# --- 1. DASHBOARD VIEW (Updated with Stats) ---
def home(request):
    # 1. Total Entries (Real count from database)
    total_students = Student.objects.count()
    
    # 2. Pending Tasks: count tasks submitted without task details (empty or whitespace)
    pending_count = 0
    for t in Task.objects.all():
        if not (t.description and t.description.strip()):
            pending_count += 1
    
    # 3. Departments (Fixed count as requested: Web Dev, Cloud, DB, Infra, Cybersec, Data Science)
    # Make department count reflect distinct departments stored in students
    dept_count = Student.objects.values('department').distinct().count()
    
    context = {
        'total_students': total_students,
        'pending_count': pending_count,
        'dept_count': dept_count
    }
    return render(request, 'index.html', context)

# --- 2. ADD DATA ---
def add_data(request):
    if request.method == "POST":
        first_name = request.POST.get('fname')
        last_name = request.POST.get('lname')
        email_addr = request.POST.get('email', '').strip()
        dept = request.POST.get('department', '').strip()
        # Allow overriding department with a typed-in new value from the form
        dept_new = request.POST.get('dept_new', '').strip()
        if dept_new:
            dept = dept_new

        # Validate department presence
        if not dept or dept == '__other__':
            messages.error(request, "Please select or enter a department.")
            return redirect('/?tab=entry')
        # Validate email format
        if not email_addr:
            messages.error(request, "Please enter an email address.")
            return redirect('/?tab=entry')
        validator = EmailValidator()
        try:
            validator(email_addr)
            # Ensure domain has a dot (reject addresses like asf@gm)
            if '@' not in email_addr or '.' not in email_addr.split('@')[-1]:
                raise ValidationError('Invalid domain')
        except ValidationError:
            messages.error(request, "Please enter a valid email address (e.g. user@gmail.com).")
            return redirect('/?tab=entry')
        desc = request.POST.get('description')
        full_name = f"{first_name} {last_name}"
        
        try:
            # 1. Save Student (The Parent)
            new_student = Student(name=full_name, email=email_addr, age=21, department=dept)
            new_student.save()

            # 2. Save Task (Linked to Student)
            new_task = Task(student=new_student, description=desc)
            new_task.save()

            # 3. Save Course (Linked to Student)
            new_course = Course(student=new_student, title=dept, description=desc)
            new_course.save()

            messages.success(request, "Data saved successfully!")
            
        except IntegrityError:
            messages.error(request, "Error: That email address is already registered.")

        return redirect('home')
        
    return redirect('home')

# --- 3. DELETE STUDENT LOGIC ---
def delete_student(request, id):
    student = get_object_or_404(Student, id=id)
    student.delete() 
    messages.success(request, "Record deleted successfully!")
    return redirect('student_list') 

# --- 4. LIST VIEWS ---
def student_list(request):
    students = Student.objects.all()
    return render(request, 'core/student_list.html', {'students': students})

def course_list(request):
    # Build a list of unique courses by title to avoid duplicates
    unique_courses = []
    seen_titles = set()
    for c in Course.objects.order_by('title'):
        if c.title not in seen_titles:
            seen_titles.add(c.title)
            unique_courses.append(c)

    return render(request, 'core/course_list.html', {'courses': unique_courses})

# --- 5. EXPORT TO EXCEL/CSV ---
def export_students_csv(request):
    # Setup the response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="student_report.csv"'

    # Create CSV writer
    writer = csv.writer(response)
    writer.writerow(['ID', 'Name', 'Email', 'Department', 'Task Description'])

    # Write data
    students = Student.objects.all()
    for student in students:
        task = student.task_set.first()
        task_desc = task.description if task else "No Task Assigned"
        writer.writerow([student.id, student.name, student.email, student.department, task_desc])

    return response

# --- 6. DELETE COURSE LOGIC ---
def delete_course(request, id):
    try:
        course = Course.objects.get(id=id)
    except Course.DoesNotExist:
        messages.error(request, "Department not found or already deleted.")
        return redirect('course_list')

    # Delete students associated with this department title
    dept_title = course.title
    related_students = Student.objects.filter(department=dept_title)
    related_count = related_students.count()
    if related_count > 0:
        related_students.delete()

    # Delete all Course entries with the same title (remove department records)
    Course.objects.filter(title=dept_title).delete()

    messages.success(request, "Department and related student entries deleted successfully!")
    return redirect('course_list')