from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal

# ✅ Enquiry Model
class Enquiry(models.Model):
    name = models.CharField(max_length=100)
    contactno = models.CharField(max_length=15)
    email = models.EmailField(max_length=100)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    enqdate = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class LoginInfo(models.Model):
    usertype = models.CharField(max_length=20)
    username = models.CharField(max_length=100)
    password = models.CharField(max_length=256)
    status = models.CharField(max_length=10, default='active')

    def __str__(self):
        return self.username


class Homeowner(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    is_blocked = models.BooleanField(default=False)
    profile_pic = models.ImageField(upload_to='homeowner_profiles/', default='default_avatar.jpg', blank=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)  # ✅ added

    def __str__(self):
        return self.user.first_name


class Contractor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    is_blocked = models.BooleanField(default=False)
    profile_pic = models.ImageField(upload_to='contractor_profiles/', default='default_avatar.jpg', blank=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)  # ✅ added

    @property
    def status(self):
        return not self.is_blocked

    def __str__(self):
        return self.user.first_name




class Project(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
    ]

    PROJECT_TYPE_CHOICES = [
        ('residential', 'Residential'),
        ('commercial', 'Commercial'),
        ('industrial', 'Industrial'),
    ]

    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    contractor = models.ForeignKey('Contractor', on_delete=models.SET_NULL, null=True, blank=True)

    name = models.CharField(max_length=200)
    project_type = models.CharField(max_length=20, choices=PROJECT_TYPE_CHOICES, default='residential')
    project_description = models.TextField(blank=True, null=True)

    duration = models.PositiveIntegerField(help_text="Duration in days", blank=True, null=True)
    location = models.CharField(max_length=255)
    plot_size = models.CharField(max_length=50, blank=True, null=True)
    HOUSE_TYPES = [
        ('duplex', 'Duplex'),
        ('bungalow', 'Bungalow'),
        ('villa', 'Villa'),
        ('independent_floor', 'Independent Floor'),
        ('flat', 'Modern Flat'),
    ]
    house_type = models.CharField(max_length=100, blank=True, null=True,choices=HOUSE_TYPES)
    floors = models.PositiveIntegerField(blank=True, null=True)
    basement = models.CharField(max_length=10, choices=[('yes', 'Yes'), ('no', 'No')], blank=True, null=True)
    parking = models.CharField(max_length=10, choices=[('yes', 'Yes'), ('no', 'No')], blank=True, null=True)
    bedrooms = models.PositiveIntegerField(blank=True, null=True)
    bathrooms = models.PositiveIntegerField(blank=True, null=True)
    kitchen_each_floor = models.CharField(max_length=10, choices=[('yes', 'Yes'), ('no', 'No')], blank=True, null=True)
    additional_rooms = models.CharField(max_length=500, blank=True, null=True)
    outdoor_areas = models.CharField(max_length=500, blank=True, null=True)
    material = models.CharField(max_length=100, blank=True, null=True)
    style = models.CharField(max_length=100, blank=True, null=True)
    solar_panel = models.BooleanField(default=False)
    rainwater_harvesting = models.BooleanField(default=False)
    reference_link = models.URLField(blank=True, null=True)
    special_requirements = models.TextField(blank=True, null=True)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    budget = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        blank=True, 
        null=True, 
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Estimated budget in INR"
    )

    contract_file = models.FileField(upload_to='contracts/', null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    is_verified=models.CharField(max_length=10,default='no')

    def __str__(self):
        return f"{self.name} - {self.status}"

    class Meta:
        ordering = ['-created_at']  # Latest projects first


class AssignedProject(models.Model):
    contractor = models.ForeignKey(Contractor, on_delete=models.CASCADE)
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    contract_accepted = models.BooleanField(default=False)
    contract_rejected = models.BooleanField(default=False)
    contract_file = models.FileField(upload_to='contracts/', null=True, blank=True)


