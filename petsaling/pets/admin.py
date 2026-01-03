from django.contrib import admin

# Register your models here.
# pets/admin.py
from django.contrib import admin
from .models import Pet, Order, AdoptionApplication

# Register the models to make them manageable via /admin/
admin.site.register(Pet)
admin.site.register(Order)
admin.site.register(AdoptionApplication)