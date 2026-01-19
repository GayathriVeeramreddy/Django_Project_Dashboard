from django.contrib import admin
from django.urls import path
from portal import views 

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Main Views
    path('', views.home, name='home'),
    path('add_data/', views.add_data, name='add_data'),
    
    # Delete View
    path('delete/<int:id>/', views.delete_student, name='delete_student'),
    
    # REMOVE or COMMENT OUT this line to stop the loop error:
    # path('core/', include('core.urls')), 
]