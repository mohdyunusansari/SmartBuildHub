from django.contrib import admin
from .models import Enquiry, LoginInfo, Homeowner, Contractor, Project

# Register your models here.
admin.site.register(Enquiry)
admin.site.register(LoginInfo)
admin.site.register(Homeowner)
admin.site.register(Contractor)
admin.site.register(Project)
