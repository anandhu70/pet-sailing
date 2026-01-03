from django.urls import path
from .views import (
    CampaignListView,
    CampaignCreateView,
    CampaignUpdateView,
    CampaignDeleteView
)

urlpatterns = [
    path('', CampaignListView.as_view(), name='campaign_list'),
    path('add/', CampaignCreateView.as_view(), name='campaign_add'),
    path('<int:pk>/edit/', CampaignUpdateView.as_view(), name='campaign_edit'),
    path('<int:pk>/delete/', CampaignDeleteView.as_view(), name='campaign_delete'),
]
