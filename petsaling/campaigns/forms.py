from django import forms
from .models import Campaign


class CampaignForm(forms.ModelForm):
    class Meta:
        model = Campaign
        fields = [
            'title',
            'description',
            'image',
            'start_date',
            'end_date',
            'is_active'
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full p-2 border rounded',
                'placeholder': 'Campaign title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full p-2 border rounded',
                'rows': 4,
                'placeholder': 'Campaign description'
            }),
            'start_date': forms.DateInput(attrs={
                'type': 'date',   # calendar picker
                'class': 'w-full p-2 border rounded'
            }),
            'end_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'w-full p-2 border rounded'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'mr-2'
            })
        }
