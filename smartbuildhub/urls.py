from django.contrib import admin 
from django.urls import path, include
from django.views.generic import RedirectView
from mainapp import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [

    # Admin
    path('admin/', admin.site.urls),
    path('adminpanel/', RedirectView.as_view(url='/admin/', permanent=False)),
    path('dashboard/', include('adminapp.urls')),

    # Static pages
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('projects/', views.projects, name='projects'),
    path('services/', views.services, name='services'),

    # Auth
    path('login/', views.custom_login_view, name='login'),
    path('adminlogin/', views.adminlogin, name='adminlogin'),
    path('forgetpass/', views.forgetpass, name='forgetpass'),
    path('resetpass/', views.resetpass, name='resetpass'),

    # Homeowners
    path('home-owners-log/', views.home_owners_log, name='home_owners_log'),
    path('homeownerdashboard/', views.homeownersdash, name='homeownersdash'),
    path('homeowner/change-password/', views.change_homeowner_password, name='changehomepass'),
    path('homeowner/add-projects/', views.add_project, name='add_projects'),
    path('homeowner/projects/', views.homeowner_projects_view, name='homeowner_projects'),
    path('homeowner/running-projects/', views.running_projects_view, name='running_projects'),
    path('homeowner/completed-projects/', views.completed_projects_view, name='completed_projects'),
    path('homeowner/pending-approvals/', views.pending_approvals_view, name='pending_approvals'),
    path('homeowner/edit-profile/', views.homeowner_edit_profile, name='homeowner_edit_profile'),
    path('homeowner/view-profile/', views.homeowner_profile, name='view_home_profile'),

    path('manage_homeowners/', views.manage_homeowners, name='manage_homeowners'),
    path('manage_homeowners/block/<int:id>/', views.block_homeowner, name='block_homeowner'),
    path('manage_homeowners/unblock/<int:id>/', views.unblock_homeowner, name='unblock_homeowner'),
    path('manage_homeowners/delete/<int:id>/', views.delete_homeowner, name='delete_homeowner'),

    # Contractors
    path('contractor-login/', views.contractors_log, name='contractors_log'),
    path('contractordashboard/', views.contractorsdash, name='contractorsdash'),
    path('contractorlogout/', views.contractor_logout, name='contractor_logout'),
    path('contractor/change-password/', views.change_contractor_password, name='changecontractorpass'),

    path('contractors/edit-profile/', views.contractor_edit_profile, name='contractor_edit_profile'),
    path('contractors/view-profile/', views.view_contractor_profile, name='view_contractor_profile'),

    path('manage_contractors/', views.manage_contractors, name='manage_contractors'),
    path('contractors/block/<int:id>/', views.block_contractor, name='block_contractor'),
    path('contractors/unblock/<int:id>/', views.unblock_contractor, name='unblock_contractor'),
    path('contractors/delete/<int:id>/', views.delete_contractor, name='delete_contractor'),

    # Contractor Projects (custom)
    path('contractor/contracts-uploaded/', views.contracts_uploaded, name='contracts_uploaded'),
    path('contractor/view-project/<int:project_id>/', views.view_project_details_contractor, name='view_project_details_contractor'),
    path('contractor/accept-project/<int:project_id>/', views.accept_project, name='accept_project'),

    # Admin Project Approvals
    path('pending-projects/', views.admin_pending_projects, name='pending_projects'),
    path('approve-project/<int:project_id>/', views.approve_project, name='approve_project'),
    path('reject-project/<int:project_id>/', views.reject_project, name='reject_project'),

    # Shared project view (admin)
    path('project-details/<int:project_id>/', views.view_project_details, name='view_project_details'),

    # Contractor assignments (old, keep if needed)
    path('contractors/view-projects/', views.contractor_view_projects, name='contractor_view_projects'),
    path('contractors/contract-projects/', views.view_uploaded_contracts, name='contract_uploaded_projects'),

    # Accept/Reject from contract assignment
    path('contractor/accept-contract/<int:project_id>/', views.accept_contract, name='accept_contract'),
    path('contractor/reject-contract/<int:project_id>/', views.reject_contract, name='reject_contract'),

    # View user details
    path('contractor-details/<int:id>/', views.view_contractor_details, name='view_contractor_details'),
    path('view_homeowner/<int:id>/', views.view_homeowner_details, name='view_homeowner_details'),
]

# Serve MEDIA files
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
