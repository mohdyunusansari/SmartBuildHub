from django.urls import path
from adminapp import views

urlpatterns = [
    path('', views.admindash, name='admindash'),
    path('changepass/', views.changepass, name='changepass'),
    path('logout/', views.adminlogout, name='adminlogout'),

    # Enquiries
    path('viewenq/', views.viewenq, name='viewenq'),
    path('delenq/<int:id>/', views.delenq, name='delenq'),

    # Manage Homeowners
    path('manage_homeowners/', views.manage_homeowners, name='manage_homeowners'),
    path('manage_homeowners/toggle/<int:id>/', views.toggle_homeowner_status, name='toggle_homeowner'),
    path('manage_homeowners/delete/<int:id>/', views.delete_homeowner, name='delete_homeowner'),

    # Manage Contractors
    path('manage_contractors/', views.manage_contractors, name='manage_contractors'),

    # Optional: You can add more views here later if needed
]
