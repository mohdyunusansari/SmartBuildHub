from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.hashers import check_password, make_password
from django.db.models import Count
from mainapp.models import LoginInfo, Homeowner, Enquiry, Project

# ✅ Admin Dashboard
def admindash(request):
    if 'adminid' not in request.session:
        messages.error(request, "You are not logged in")
        return redirect('adminlogin')
    return render(request, 'admindash.html')

# ✅ Admin Logout
def adminlogout(request):
    request.session.pop('adminid', None)
    messages.success(request, "You are logged out")
    return redirect('adminlogin')

# ✅ View Enquiries
def viewenq(request):
    if 'adminid' not in request.session:
        messages.error(request, "You are not logged in")
        return redirect('adminlogin')
    enqs = Enquiry.objects.all()
    return render(request, 'viewenq.html', {'enqs': enqs})

# ✅ Delete Enquiry
def delenq(request, id):
    if 'adminid' not in request.session:
        messages.error(request, "You are not logged in")
        return redirect('adminlogin')
    Enquiry.objects.filter(id=id).delete()
    messages.success(request, 'Enquiry Deleted Successfully')
    return redirect('viewenq')

# ✅ Manage Homeowners
def manage_homeowners(request):
    if 'adminid' not in request.session:
        messages.error(request, "You are not logged in")
        return redirect('adminlogin')
    homeowners = Homeowner.objects.all()
    return render(request, 'manage_homeowners.html', {'homeowners': homeowners})

# ✅ Toggle Block/Unblock Homeowner
def toggle_homeowner_status(request, id):
    if 'adminid' not in request.session:
        messages.error(request, "You are not logged in")
        return redirect('adminlogin')

    homeowner = get_object_or_404(Homeowner, id=id)
    homeowner.is_blocked = not homeowner.is_blocked
    homeowner.save()
    status = "blocked" if homeowner.is_blocked else "unblocked"
    messages.success(request, f"Homeowner has been {status}.")
    return redirect('manage_homeowners')

# ✅ Delete Homeowner
def delete_homeowner(request, id):
    if 'adminid' not in request.session:
        messages.error(request, "You are not logged in")
        return redirect('adminlogin')
    Homeowner.objects.filter(id=id).delete()
    messages.success(request, "Homeowner has been deleted.")
    return redirect('manage_homeowners')

# ✅ Change Admin Password
def changepass(request):
    if 'adminid' not in request.session:
        messages.error(request, "You are not logged in")
        return redirect('adminlogin')

    if request.method == 'POST':
        oldpwd = request.POST.get('oldpwd')
        newpwd = request.POST.get('newpwd')
        confirmpwd = request.POST.get('confirmpwd')

        try:
            admin = LoginInfo.objects.get(username=request.session['adminid'])

            if not check_password(oldpwd, admin.password):
                messages.error(request, "Old password is incorrect.")
            elif newpwd != confirmpwd:
                messages.error(request, "New and Confirm password do not match.")
            elif check_password(newpwd, admin.password):
                messages.error(request, "New password must be different from old password.")
            else:
                admin.password = make_password(newpwd)
                admin.save()
                messages.success(request, "Password changed successfully.")
                return redirect('admindash')

        except LoginInfo.DoesNotExist:
            messages.error(request, "Admin account not found.")
            return redirect('adminlogin')

    return render(request, 'changepass.html')

# ✅ Manage Contractors
def manage_contractors(request):
    if 'adminid' not in request.session:
        messages.error(request, "You are not logged in")
        return redirect('adminlogin')
    return render(request, 'manage_contractors.html')

# ✅ Homeowner Dashboard
def homeownersdash(request):
    if 'homeownerid' not in request.session:
        messages.error(request, "You must log in first.")
        return redirect('home_owners_log')

    homeowner = get_object_or_404(Homeowner, id=request.session['homeownerid'])

    total_projects = Project.objects.filter(owner=homeowner).count()
    ongoing_projects = Project.objects.filter(owner=homeowner, status='ongoing').count()
    completed_projects = Project.objects.filter(owner=homeowner, status='completed').count()
    pending_approvals = Project.objects.filter(owner=homeowner, status='pending').count()

    return render(request, 'homeownersdash.html', {
        'homeowner': homeowner,
        'total_projects': total_projects,
        'ongoing_projects': ongoing_projects,
        'completed_projects': completed_projects,
        'pending_approvals': pending_approvals
    })

# ✅ Change Homeowner Password
def change_homeowner_password(request):
    if 'homeownerid' not in request.session:
        messages.error(request, "Please log in first.")
        return redirect('home_owners_log')

    homeowner = get_object_or_404(Homeowner, id=request.session['homeownerid'])

    if request.method == 'POST':
        oldpwd = request.POST.get('oldpwd')
        newpwd = request.POST.get('newpwd')
        confirmpwd = request.POST.get('confirmpwd')

        if not check_password(oldpwd, homeowner.password):
            messages.error(request, "Old password is incorrect.")
        elif newpwd != confirmpwd:
            messages.error(request, "New and Confirm password do not match.")
        elif check_password(newpwd, homeowner.password):
            messages.error(request, "New password must be different from old password.")
        else:
            homeowner.password = make_password(newpwd)
            homeowner.save()
            messages.success(request, "Password changed successfully.")
            return redirect('homeownersdash')

    return render(request, 'changehomepass.html', {'homeowner': homeowner})

# ✅ Project Views for Homeowner
def homeowner_projects_view(request):
    return render(request, 'homeowner/homeowner_projects.html')

def add_projects_view(request):
    outdoor_areas = [
        "Balcony", "Terrace Garden", "Lawn", "Veranda", "Parking Space", "Swimming Pool"
    ]
    return render(request, 'homeowner/add_project.html', {'outdoor_areas': outdoor_areas})

def running_projects_view(request):
    if 'homeownerid' not in request.session:
        return redirect('home_owners_log')

    homeowner = get_object_or_404(Homeowner, id=request.session['homeownerid'])
    projects = Project.objects.filter(status='ongoing', owner=homeowner)
    return render(request, 'homeowner/running_projects.html', {'projects': projects})

def completed_projects_view(request):
    if 'homeownerid' not in request.session:
        return redirect('home_owners_log')

    homeowner = get_object_or_404(Homeowner, id=request.session['homeownerid'])
    projects = Project.objects.filter(status='completed', owner=homeowner)
    return render(request, 'homeowner/completed_projects.html', {'projects': projects})

def pending_approvals_view(request):
    if 'homeownerid' not in request.session:
        return redirect('home_owners_log')

    homeowner = get_object_or_404(Homeowner, id=request.session['homeownerid'])
    projects = Project.objects.filter(status='pending', owner=homeowner)
    return render(request, 'homeowner/pending_approvals.html', {'projects': projects})
