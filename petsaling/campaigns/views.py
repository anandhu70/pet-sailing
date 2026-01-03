from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

from .models import Campaign
from .forms import CampaignForm


class AdminOnlyMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_superuser


#  Campaign List 
class CampaignListView(View):
    def get(self, request):
        campaigns = Campaign.objects.filter(is_active=True)
        return render(request, "campaigns/campaign_list.html", {
            "campaigns": campaigns
        })


#  ADD CAMPAIGN 
class CampaignCreateView(LoginRequiredMixin, AdminOnlyMixin, View):
    def get(self, request):
        form = CampaignForm()
        return render(request, "campaigns/campaign_form.html", {
            "form": form
        })

    def post(self, request):
        form = CampaignForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("campaign_list")

        return render(request, "campaigns/campaign_form.html", {
            "form": form
        })


#  EDIT CAMPAIGN (Admin only)
class CampaignUpdateView(LoginRequiredMixin, AdminOnlyMixin, View):
    def get(self, request, pk):
        campaign = get_object_or_404(Campaign, pk=pk)
        form = CampaignForm(instance=campaign)
        return render(request, "campaigns/campaign_form.html", {
            "form": form,
            "campaign": campaign
        })

    def post(self, request, pk):
        campaign = get_object_or_404(Campaign, pk=pk)
        form = CampaignForm(request.POST, request.FILES, instance=campaign)

        if form.is_valid():
            form.save()
            return redirect("campaign_list")

        return render(request, "campaigns/campaign_form.html", {
            "form": form,
            "campaign": campaign
        })


#  DELETE CAMPAIGN 
class CampaignDeleteView(LoginRequiredMixin, AdminOnlyMixin, View):
    def get(self, request, pk):
        campaign = get_object_or_404(Campaign, pk=pk)
        return render(request, "campaigns/campaign_confirm_delete.html", {
            "campaign": campaign
        })

    def post(self, request, pk):
        campaign = get_object_or_404(Campaign, pk=pk)
        campaign.delete()
        return redirect("campaign_list")
