"""
URL configuration for petsaling project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
#



# PetSalesProject/urls.py

from django.contrib import admin
from django.urls import path, include
from django.conf import settings 
from django.conf.urls.static import static 
from pets import views as pet_views

urlpatterns = [
    
    path('', include('pets.urls')),

    # 2. Django Built-in Auth Paths
    path('register/', pet_views.RegisterView.as_view(), name='register'),
    path('', include('django.contrib.auth.urls')),
    
    # 3. Django Admin Site: Must be defined last.
    path('admin/', admin.site.urls), 
    path('campaigns/', include('campaigns.urls')),

]

# Serving media files during development (Necessary if you use ImageField)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)