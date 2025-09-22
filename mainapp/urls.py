from django.contrib import admin 
from django.urls import path, include
from mainapp import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Public Pages
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('login/', views.custom_login_view, name='login'),

    path('projects/', views.projects, name='projects'),
    path('services/', views.services, name='services'),

    # Admin Authentication
    path('adminlogin/', views.adminlogin, name='adminlogin'),
    path('forgetpass/', views.forgetpass, name='forgetpass'),
    path('resetpass/', views.resetpass, name='resetpass'),

    # Homeowner Sign In / Sign Up
    path('home-owners-log/', views.home_owners_log, name='home_owners_log'),
    path('contractor-login/', views.contractors_log, name='contractors_log'),

    # Dashboards
    path('homeownerdashboard/', views.homeownersdash, name='homeownersdash'),
    path('homeownerlogout/', views.homeowner_logout, name='homeowner_logout'),
    path('contractordashboard/', views.contractorsdash, name='contractorsdash'),
    path('contractorlogout/', views.contractor_logout, name='contractor_logout'),

    # Project Views (valid ones only in mainapp)
    path('homeowner/projects/', views.homeowner_projects_view, name='homeowner_projects'),
    path('homeowner/running-projects/', views.running_projects_view, name='running_projects'),
    path('homeowner/completed-projects/', views.completed_projects_view, name='completed_projects'),
    path('homeowner/pending-approvals/', views.pending_approvals_view, name='pending_approvals'),

    # ✅ Include adminapp urls properly
    path('adminpanel/', include('adminapp.urls')), 
    path('homeowner/edit-profile/', views.homeowner_edit_profile, name='homeowner_edit_profile'),
    path('contractors/available-projects/', views.available_projects, name='available_projects'),
    path('homeowners/view-projects/', views.homeowner_projects, name='view_homeowner_projects'),
    path('referral/', views.referral_page, name='referral_page'),


    
    

]
