

from django import forms
from .models import Pet, UserProfile

class PetForm(forms.ModelForm):
    """Form for creating and updating Pet objects."""
    class Meta:
        model = Pet
        fields = ['name', 'species', 'breed', 'description', 'price', 'status', 'image'] 
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'price': forms.NumberInput(attrs={'step': '0.01'}),
        }

class UserProfileForm(forms.ModelForm):
    """Form for users to update their contact and location details."""
    class Meta:
        model = UserProfile
        fields = ['phone_number', 'address', 'location_text']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
        }