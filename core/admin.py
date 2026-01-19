from django.contrib import admin
from .models import Student, Course, Task  # Import Task instead of Enrollment

# Register your models here so they show up in the Admin Panel
admin.site.register(Student)
admin.site.register(Course)
admin.site.register(Task)