from django.contrib import admin
from django.urls import path
from portal import views 

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # --- 1. DASHBOARD & ADD DATA ---
    path('', views.home, name='home'),
    path('add_data/', views.add_data, name='add_data'),
    
    # --- 2. DELETE FUNCTIONS ---
    path('delete/<int:id>/', views.delete_student, name='delete_student'),
    path('delete_course/<int:id>/', views.delete_course, name='delete_course'),

    # --- 3. LIST PAGES ---
    path('core/students/', views.student_list, name='student_list'),
    path('core/courses/', views.course_list, name='course_list'),

    # --- 4. EXPORT ---
    path('export/csv/', views.export_students_csv, name='export_csv'),
]