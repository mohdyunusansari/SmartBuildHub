from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password, check_password
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django import forms
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.admin.views.decorators import staff_member_required
from .decorators import contractor_required
from .models import AssignedProject



# ✅ Forms import
from .forms import TempContractorEditForm, TempHomeownerEditForm

# ✅ Models import
from .models import Contractor, Homeowner



from mainapp.models import (
    Homeowner, Contractor, Project, Enquiry, LoginInfo
)

# ---------- Static Pages ----------
def index(request):
    return render(request, 'index.html')

def about(request):
    return render(request, 'about.html')

def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        contactno = request.POST.get('contactno')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        Enquiry.objects.create(name=name, contactno=contactno, email=email, subject=subject, message=message)
        messages.success(request, "Your enquiry has been submitted successfully.")
        return redirect('contact')

    return render(request, 'contact.html')

def custom_login_view(request):
    return render(request, 'login.html')

def projects(request):
    return render(request, 'projects.html')

def services(request):
    return render(request, 'services.html')

# ---------- Admin Login ----------
def adminlogin(request):
    if request.method == 'POST':
        email = request.POST.get('username')  # still name=username in form
        password = request.POST.get('password')

        user_qs = User.objects.filter(email=email)

        if user_qs.exists():
            user_obj = user_qs.first()
            user = authenticate(request, username=user_obj.username, password=password)

            if user is not None and user.is_staff:
                auth_login(request, user)  # ✅ Yeh line change hui
                request.session['adminid'] = user.username
                messages.success(request, "Welcome Admin")
                return redirect('admindash')
            else:
                messages.error(request, "Invalid email or password")
        else:
            messages.error(request, "Email not found")

    return render(request, 'adminlogin.html')


# ---------- Admin Forgot / Reset ----------
def forgetpass(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = LoginInfo.objects.get(username=email)
            request.session['reset_email'] = email
            return redirect('resetpass')
        except LoginInfo.DoesNotExist:
            messages.error(request, "No account found with that email.")
            return redirect('forgetpass')

    return render(request, 'forgetpass.html')

def resetpass(request):
    if request.method == 'POST':
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        email = request.session.get('reset_email')

        if not email:
            messages.error(request, "Session expired. Please try again.")
            return redirect('forgetpass')

        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return redirect('resetpass')

        try:
            user = LoginInfo.objects.get(username=email)
            user.password = make_password(password1)
            user.save()
            request.session.pop('reset_email', None)
            messages.success(request, "Password has been reset successfully! Please login.")
            return redirect('adminlogin')
        except LoginInfo.DoesNotExist:
            messages.error(request, "User not found.")
            return redirect('forgetpass')

    return render(request, 'resetpass.html')

# ---------- Homeowner Auth ----------

def home_owners_log(request):
    if request.method == "POST":
        form_type = request.POST.get('form_type')

        if form_type == 'signup':
            # 🔑 Get signup values safely
            name = request.POST.get('name')
            email = request.POST.get('email')
            password = request.POST.get('password')
            phone = request.POST.get('phone')
            address = request.POST.get('address')

            # 👤 Create user & homeowner
            user = User.objects.create(
                username=email,
                email=email,
                password=make_password(password),
                first_name=name
            )
            Homeowner.objects.create(user=user, phone=phone, address=address)
            messages.success(request, "Account created successfully!")
            return redirect('/home-owners-log/?tab=signin')

        elif form_type == 'signin':
            email = request.POST.get('email')
            password = request.POST.get('password')

            try:
                user = User.objects.get(email=email)
                if check_password(password, user.password):
                    homeowner = Homeowner.objects.get(user=user)
                    auth_login(request, user)

                    request.session['homeownerid'] = homeowner.id
                    messages.success(request, "Login successful!")
                    return redirect('homeownersdash')
                else:
                    messages.error(request, "Incorrect password.")
            except (User.DoesNotExist, Homeowner.DoesNotExist):
                messages.error(request, "No account found with this email.")

    return render(request, 'homeowner/home_owners_log.html')

@never_cache
def homeownersdash(request):
    if 'homeownerid' not in request.session:
        messages.error(request, "You must log in first.")
        return redirect('home_owners_log')

    homeowner = Homeowner.objects.get(id=request.session['homeownerid'])
    user = homeowner.user  # 👈 Yeh zaruri hai, kyunki Project me owner = User hai

    total_projects = Project.objects.filter(owner=user).count()
    ongoing_projects = Project.objects.filter(owner=user, status='ongoing').count()
    completed_projects = Project.objects.filter(owner=user, status='completed').count()
    pending_approvals = Project.objects.filter(owner=user, status='pending').count()

    return render(request, 'homeownersdash.html', {
        'homeowner': homeowner,
        'total_projects': total_projects,
        'ongoing_projects': ongoing_projects,
        'completed_projects': completed_projects,
        'pending_approvals': pending_approvals
    })


class TempHomeownerEditForm(forms.ModelForm):
    first_name = forms.CharField(max_length=30)
    last_name = forms.CharField(max_length=30)
    email = forms.EmailField()

    class Meta:
        model = Homeowner
        fields = ['first_name', 'last_name', 'email', 'phone', 'address']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['first_name'].initial = user.first_name
            self.fields['last_name'].initial = user.last_name
            self.fields['email'].initial = user.email

class TempHomeownerEditForm(forms.ModelForm):
    first_name = forms.CharField(max_length=30)
    last_name = forms.CharField(max_length=30)
    email = forms.EmailField()

    class Meta:
        model = Homeowner
        fields = ['first_name', 'last_name', 'email', 'phone', 'address']  # ✅ abhi image nahi joda

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['first_name'].initial = user.first_name
            self.fields['last_name'].initial = user.last_name
            self.fields['email'].initial = user.email



def homeowner_edit_profile(request):
    if 'homeownerid' not in request.session:
        return redirect('home_owners_log')

    homeowner = Homeowner.objects.get(id=request.session['homeownerid'])

    if request.method == 'POST':
        form = TempHomeownerEditForm(request.POST, request.FILES, instance=homeowner, user=homeowner.user)
        if form.is_valid():
            homeowner = form.save(commit=False)

            # Update user
            user = homeowner.user
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.email = form.cleaned_data['email']
            user.save()

            # ✅ Profile Picture Removal Logic
            if 'remove_profile_pic' in request.POST:
                if homeowner.profile_pic:
                    homeowner.profile_pic.delete(save=False)
                    homeowner.profile_pic = None

            # ✅ New Profile Picture Upload
            elif 'profile_pic' in request.FILES:
                homeowner.profile_pic = request.FILES['profile_pic']

            homeowner.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('homeownersdash')
    else:
        form = TempHomeownerEditForm(instance=homeowner, user=homeowner.user)

    return render(request, 'homeowner/homeowner_edit_profile.html', {
        'form': form,
        'homeowner': homeowner
    })




# views.py
@login_required
def homeowner_profile(request):
    print("✅ View: homeowner_profile called")  # Already hai
    try:
        homeowner = Homeowner.objects.get(user=request.user)
        print("🎯 Homeowner found:", homeowner)
        print("👤 User:", homeowner.user)
        print("📧 Email:", homeowner.user.email)
    except Homeowner.DoesNotExist:
        return redirect('home_owners_log')

    return render(request, 'homeowner/view_home_profile.html', {'homeowner': homeowner})


# chenge homeowner password
def change_homeowner_password(request):
    if 'homeownerid' not in request.session:
        messages.error(request, "Please log in first.")
        return redirect('home_owners_log')

    homeowner = Homeowner.objects.get(id=request.session['homeownerid'])

    if request.method == 'POST':
        oldpwd = request.POST.get('oldpwd')
        newpwd = request.POST.get('newpwd')
        confirmpwd = request.POST.get('confirmpwd')

        if not check_password(oldpwd, homeowner.user.password):
            messages.error(request, "Old password is incorrect.")
        elif newpwd != confirmpwd:
            messages.error(request, "Passwords do not match.")
        elif check_password(newpwd, homeowner.user.password):
            messages.error(request, "New password must be different.")
        else:
            homeowner.user.password = make_password(newpwd)
            homeowner.user.save()
            messages.success(request, "Password changed successfully.")
            return redirect('homeownersdash')

    return render(request, 'changehomepass.html', {'homeowner': homeowner})

def homeowner_logout(request):
    request.session.pop('homeownerid', None)
    messages.success(request, "Logged out successfully.")
    return redirect('home_owners_log')

# ---------- Contractor Auth ----------
def contractors_log(request):
    if request.method == 'POST':
        form_type = request.POST.get('form_type')

        if form_type == 'signup':
            name = request.POST.get('name')
            email = request.POST.get('email')
            password = request.POST.get('password')
            phone = request.POST.get('phone')
            address = request.POST.get('address')

            # 🔐 Prevent duplicate email (username)
            if User.objects.filter(username=email).exists():
                messages.error(request, "This email is already registered.")
                return redirect('/contractor-login/?tab=signup')

            # ✅ Create user and contractor profile
            user = User.objects.create(
                username=email,
                email=email,
                password=make_password(password),
                first_name=name
            )
            Contractor.objects.create(user=user, phone=phone, address=address)

            messages.success(request, "Account created successfully!")
            return redirect('/contractor-login/?tab=signin')

        elif form_type == 'signin':
            email = request.POST.get('email')
            password = request.POST.get('password')

            try:
                user = User.objects.get(username=email)  # username = email
                if check_password(password, user.password):
                    contractor = Contractor.objects.get(user=user)
                    if contractor.status:  # ✅ check active
                        auth_login(request, user)
                        request.session['contractorid'] = contractor.id
                        messages.success(request, "Login successful!")
                        return redirect('contractorsdash')
                    else:
                        messages.error(request, "Your account is blocked.")
                else:
                    messages.error(request, "Incorrect password.")
            except (User.DoesNotExist, Contractor.DoesNotExist):
                messages.error(request, "No account found with this email.")

    return render(request, 'contractors/contractors_log.html')



def contractorsdash(request):
    try:
        contractor = Contractor.objects.get(user=request.user)
    except Contractor.DoesNotExist:
        messages.error(request, "Contractor profile not found.")
        return redirect('contractors_log')
    
    total_projects = Project.objects.filter(contractor=contractor).count()
    ongoing_projects = Project.objects.filter(contractor=contractor, status='Ongoing').count()
    completed_projects = Project.objects.filter(contractor=contractor, status='Completed').count()
    pending_approvals = Project.objects.filter(contractor=contractor, status='Pending').count()

    context = {
        'contractor': contractor,
        'total_projects': total_projects,
        'ongoing_projects': ongoing_projects,
        'completed_projects': completed_projects,
        'pending_approvals': pending_approvals,
    }
    return render(request, 'contractorsdash.html', context)



def change_contractor_password(request):
    if 'contractorid' not in request.session:
        messages.error(request, "Please log in first.")
        return redirect('contractors_log')

    contractor = Contractor.objects.get(id=request.session['contractorid'])

    if request.method == 'POST':
        oldpwd = request.POST.get('oldpwd')
        newpwd = request.POST.get('newpwd')
        confirmpwd = request.POST.get('confirmpwd')

        if not check_password(oldpwd, contractor.password):
            messages.error(request, "Old password is incorrect.")
        elif newpwd != confirmpwd:
            messages.error(request, "Passwords do not match.")
        elif check_password(newpwd, contractor.password):
            messages.error(request, "New password must be different.")
        else:
            contractor.password = make_password(newpwd)
            contractor.save()
            messages.success(request, "Password changed successfully.")
            return redirect('contractorsdash')

    return render(request, 'changecontractorpass.html', {'contractor': contractor})


@login_required
def contractor_edit_profile(request):
    contractor = get_object_or_404(Contractor, user=request.user)

    if request.method == 'POST':
        form = TempContractorEditForm(request.POST, request.FILES, instance=contractor, user=request.user)
        if form.is_valid():
            contractor = form.save(commit=False)

            # Update linked User model
            user = contractor.user
            user.first_name = form.cleaned_data.get('first_name', user.first_name)
            user.last_name = form.cleaned_data.get('last_name', user.last_name)
            user.email = form.cleaned_data.get('email', user.email)
            user.save()

            # ✅ Handle profile picture remove
            if 'remove_profile_pic' in request.POST:
                if contractor.profile_pic:
                    contractor.profile_pic.delete(save=False)
                    contractor.profile_pic = None

            # ✅ Handle new profile picture upload
            elif request.FILES.get('profile_pic'):
                contractor.profile_pic = request.FILES['profile_pic']

            # ✅ Handle show_profile checkbox
            contractor.show_profile = 'show_profile' in request.POST

            contractor.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('view_contractor_profile')

    else:
        form = TempContractorEditForm(instance=contractor, user=request.user)

    return render(request, 'contractors/contractor_edit_profile.html', {
        'form': form,
        'contractor': contractor
    })



def contractor_logout(request):
    request.session.pop('contractorid', None)
    messages.success(request, "Logged out successfully.")
    return redirect('contractors_log')

# ---------- Project Management ----------
def homeowner_projects_view(request):
    if 'homeownerid' not in request.session:
        return redirect('home_owners_log')

    homeowner_id = request.session.get('homeownerid')
    homeowner = Homeowner.objects.get(id=homeowner_id)

    # Optionally: Get user's projects if needed
    projects = Project.objects.filter(owner=homeowner.user).order_by('-created_at')

    return render(request, 'homeowner/homeowner_projects.html', {
        'homeowner': homeowner,   # ✅ Required for base/profile display
        'projects': projects      # ✅ Your actual data
    })


def add_project(request):
    if request.method == 'POST':
        user = request.user

        name = request.POST.get('project_name')
        project_type = request.POST.get('project_type')
        project_description = request.POST.get('project_description')
        duration = request.POST.get('duration')
        location = request.POST.get('location')
        plot_size = request.POST.get('plot_size')
        house_type = request.POST.get('house_type')
        floors = request.POST.get('floors')
        basement = request.POST.get('basement')
        parking = request.POST.get('parking')
        bedrooms = request.POST.get('bedrooms')
        bathrooms = request.POST.get('bathrooms')
        kitchen_each_floor = request.POST.get('kitchen_each_floor')
        material = request.POST.get('material')
        style = request.POST.get('style')
        solar_panel = request.POST.get('solar_panel') == 'on'
        rainwater_harvesting = request.POST.get('rainwater_harvesting') == 'on'
        reference_link = request.POST.get('reference_link')
        special_requirements = request.POST.get('special_requirements')
        budget = request.POST.get('budget')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')

        # ✅ Checkbox Lists
        additional_rooms = request.POST.getlist('additional_rooms')
        outdoor_areas = request.POST.getlist('outdoor_areas')
        additional_rooms_str = ', '.join(additional_rooms)
        outdoor_areas_str = ', '.join(outdoor_areas)

        Project.objects.create(
            owner=user,
            name=name,
            project_type=project_type,
            project_description=project_description,
            duration=duration,
            location=location,
            plot_size=plot_size,
            house_type=house_type,
            floors=floors,
            basement=basement,
            parking=parking,
            bedrooms=bedrooms,
            bathrooms=bathrooms,
            kitchen_each_floor=kitchen_each_floor,
            additional_rooms=additional_rooms_str,
            outdoor_areas=outdoor_areas_str,
            material=material,
            style=style,
            solar_panel=solar_panel,
            rainwater_harvesting=rainwater_harvesting,
            reference_link=reference_link,
            special_requirements=special_requirements,
            budget=budget,
            start_date=start_date,
            end_date=end_date,
            created_at=timezone.now()
        )

        messages.success(request, 'Project added successfully!')
        return redirect('homeowner_projects')

    optional_rooms = ['Puja Room', 'Study Room', 'Guest Room', 'Store Room', 'Home Theater', 'Home Gym', 'Other']
    outdoor_areas = ['Garden', 'Terrace', 'Balcony', 'Courtyard', 'Swimming Pool', 'Deck', 'Lawn', 'Driveway', 'Other']
    HOUSE_TYPES = [
        ('duplex', 'Duplex'),
        ('bungalow', 'Bungalow'),
        ('villa', 'Villa'),
        ('independent_floor', 'Independent Floor'),
        ('flat', 'Modern Flat'),
    ]

    return render(request, 'homeowner/add_projects.html', {
        'homeowner': request.user.homeowner,
        'optional_rooms': optional_rooms,
        'outdoor_areas': outdoor_areas,
        'HOUSE_TYPES' : HOUSE_TYPES
    })


def running_projects_view(request):
    if 'homeownerid' not in request.session:
        return redirect('home_owners_log')

    homeowner = Homeowner.objects.get(id=request.session['homeownerid'])

    running_projects = Project.objects.filter(owner=homeowner.user, status='ongoing')

    return render(request, 'homeowner/running_projects.html', {
        'projects': running_projects,
        'homeowner': homeowner  # ✅ Very important for header/profile
    })



def completed_projects_view(request):
    if 'homeownerid' not in request.session:
        return redirect('home_owners_log')

    homeowner_id = request.session['homeownerid']
    homeowner = Homeowner.objects.get(id=homeowner_id)

    completed_projects = Project.objects.filter(owner=homeowner.user, status='completed').order_by('-created_at')

    return render(request, 'homeowner/completed_projects.html', {
        'projects': completed_projects,
        'homeowner': homeowner  # ✅ Important to avoid VariableDoesNotExist error
    })

def pending_approvals_view(request):
    if 'homeownerid' not in request.session:
        return redirect('home_owners_log')

    homeowner_id = request.session['homeownerid']
    homeowner = Homeowner.objects.get(id=homeowner_id)

    # Filter pending projects
    pending_projects = Project.objects.filter(owner=homeowner.user, status='pending').order_by('-created_at')

    return render(request, 'homeowner/pending_approvals.html', {
        'projects': pending_projects,
        'homeowner': homeowner  # ✅ This line is required for template
    })





# ---------- Admin Managing Users ----------
def manage_homeowners(request):
    homeowners = Homeowner.objects.all()
    return render(request, 'manage_homeowners.html', {'homeowners': homeowners})

def block_homeowner(request, id):
    homeowner = get_object_or_404(Homeowner, id=id)
    homeowner.is_blocked = True
    homeowner.save()
    messages.success(request, "Homeowner blocked.")
    return redirect('manage_homeowners')

def unblock_homeowner(request, id):
    homeowner = get_object_or_404(Homeowner, id=id)
    homeowner.is_blocked = False
    homeowner.save()
    messages.success(request, "Homeowner unblocked.")
    return redirect('manage_homeowners')

def delete_homeowner(request, id):
    homeowner = get_object_or_404(Homeowner, id=id)
    homeowner.delete()
    messages.success(request, "Homeowner deleted.")
    return redirect('manage_homeowners')

def manage_contractors(request):
    query = request.GET.get('q')
    if query:
        contractors = Contractor.objects.filter(name__icontains=query) | Contractor.objects.filter(email__icontains=query)
    else:
        contractors = Contractor.objects.all()
    return render(request, 'manage_contractors.html', {'contractors': contractors})

def block_contractor(request, id):
    contractor = get_object_or_404(Contractor, id=id)
    contractor.is_blocked = True
    contractor.save()
    messages.success(request, "Contractor blocked.")
    return redirect('manage_contractors')

def unblock_contractor(request, id):
    contractor = get_object_or_404(Contractor, id=id)
    contractor.is_blocked = False
    contractor.save()
    messages.success(request, "Contractor unblocked.")
    return redirect('manage_contractors')

def delete_contractor(request, id):
    contractor = get_object_or_404(Contractor, id=id)
    contractor.delete()
    messages.success(request, "Contractor deleted.")
    return redirect('manage_contractors')


def view_contractor_profile(request):
    contractor_id = request.session.get('contractorid')
    if not contractor_id:
        return redirect('contractorsdash')  # fallback if session is empty

    contractor = get_object_or_404(Contractor, id=contractor_id)

    return render(request, 'contractors/view_contractor_profile.html', {
        'contractor': contractor
    })


def available_projects(request):
    projects = Project.objects.filter(contractor__isnull=True, status='pending')
    return render(request, 'contractors/available_projects.html', {'projects': projects})



def homeowner_projects(request):
    # tumhara logic
    return render(request, 'homeowners/view_projects.html')


def contractor_view_projects(request):
    contractor = get_object_or_404(Contractor, user=request.user)
    projects = Project.objects.filter(status='pending')
    return render(request, 'contractors/contractor_view_projects.html', {
        'contractor': contractor,
        'projects': projects,
    })


@login_required
def view_uploaded_contracts(request):
    contractor = get_object_or_404(Contractor, user=request.user)
    projects = AssignedProject.objects.filter(contractor=contractor)
    return render(request, 'contractors/view_uploaded_contracts.html', {'projects': projects})



@login_required
@contractor_required
def accept_contract(request, project_id):
    project = get_object_or_404(AssignedProject, id=project_id, contractor__user=request.user)
    project.contract_accepted = True
    project.contract_rejected = False
    project.save()
    messages.success(request, 'Contract accepted successfully.')
    return redirect('view_uploaded_contracts')

@login_required
@contractor_required
def reject_contract(request, project_id):
    project = get_object_or_404(AssignedProject, id=project_id, contractor__user=request.user)
    project.contract_rejected = True
    project.contract_accepted = False
    project.save()
    messages.error(request, 'Contract rejected.')
    return redirect('view_uploaded_contracts')




@staff_member_required
def admin_pending_projects(request):
    all_projects = Project.objects.all().order_by('-id')  # 🔄 Show all projects
    return render(request, 'adminpanel/pending_projects.html', {'projects': all_projects})


@staff_member_required(login_url='/admin/login/')
def approve_project(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    project.is_verified = 'yes'
    project.save()
    messages.success(request, f'Project "{project.name}" approved successfully.')
    return redirect('pending_projects')

@staff_member_required(login_url='/admin/login/')
def reject_project(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    project.is_verified = 'rejected'
    project.save()
    messages.warning(request, f'Project "{project.name}" has been rejected.')
    return redirect('pending_projects')


@staff_member_required
def view_project_details(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    return render(request, 'adminpanel/view_project_details.html', {'project': project})




def view_contractor_details(request, id):
    contractor = get_object_or_404(Contractor, id=id)
    return render(request, 'view_contractor_details.html', {'contractor': contractor})


def view_homeowner_details(request, id):
    homeowner = get_object_or_404(Homeowner, id=id)
    return render(request, 'view_homeowner_details.html', {'homeowner': homeowner})




@login_required
def accept_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    contractor = Contractor.objects.get(user=request.user)

    # Check if already accepted
    already = AssignedProject.objects.filter(contractor=contractor, project=project)
    if not already.exists():
        AssignedProject.objects.create(contractor=contractor, project=project)

    return redirect('contract_projects')


def contractor_view_project_details(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    try:
        contractor = Contractor.objects.get(user=request.user)
        is_assigned = AssignedProject.objects.filter(contractor=contractor, project=project).exists()
        if is_assigned:
            return render(request, 'contractors/view_project_details.html', {'project': project})
        else:
            return render(request, 'contractors/access_denied.html')  # Optional
    except Contractor.DoesNotExist:
        return render(request, 'contractors/access_denied.html')
    

@login_required
def contracts_uploaded(request):
    assigned_projects = AssignedProject.objects.filter(contract_file__isnull=False)

    context = {
        'assigned_projects': assigned_projects,
    }
    return render(request, 'contractors/contracts_uploaded.html', context)


@login_required
def contractor_view_project(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    return render(request, 'contractors/view_project_details.html', {'project': project})

@login_required
def contractor_accept_project(request, project_id):
    user = request.user
    contractor = get_object_or_404(Contractor, user=user)
    project = get_object_or_404(Project, id=project_id)

    # Check if already assigned
    existing_assignment = AssignedProject.objects.filter(project=project, contractor=contractor).first()
    if existing_assignment:
        messages.warning(request, "You have already accepted this project.")
    else:
        AssignedProject.objects.create(project=project, contractor=contractor, contract_accepted=True)
        messages.success(request, "You have successfully accepted the project.")

    return redirect('contracts_uploaded')


def view_project_details_contractor(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if request.method == 'POST':
        assigned_project = AssignedProject.objects.get(project=project)
        assigned_project.contract_accepted = True
        assigned_project.contract_rejected = False
        assigned_project.save()
        return redirect('contracts_uploaded')

    context = {
        'project': project,
    }
    return render(request, 'contractors/view_project_details_contractor.html', context)



@login_required
def upload_project(request):
    # Check if logged-in user is homeowner
    if not hasattr(request.user, 'homeowner'):
        messages.error(request, "Only homeowners can upload projects.")
        return redirect('home')  # Apne hisaab se homepage ka URL daalo

    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            project = form.save(commit=False)
            project.homeowner = request.user.homeowner  # Homeowner link karo
            project.save()

            # ✅ Contractor auto-assign (pehle available contractor lo)
            contractor = Contractor.objects.first()  
            if contractor:
                AssignedProject.objects.create(
                    contractor=contractor,
                    project=project,
                    contract_accepted=False,
                    contract_rejected=False
                )
                messages.success(request, 'Project uploaded and assigned successfully!')
            else:
                messages.warning(request, 'Project uploaded but no contractor available yet.')

            return redirect('homeowner_dashboard')  # Apna dashboard ka URL daalo
        else:
            messages.error(request, 'Error uploading project. Please check the form.')
    else:
        form = ProjectForm()
    
    return render(request, 'upload_project.html', {'form': form})
