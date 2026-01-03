

from django.urls import path
from . import views

urlpatterns = [
    # Public views 
    path('', views.PetListView.as_view(), name='home'),
    path('pet/<int:pk>/', views.PetDetailView.as_view(), name='pet_detail'),
    path('pet/<int:pk>/adopt/', views.ApplyForAdoptionView.as_view(), name='apply_for_adoption'),
    path('payment/success/', views.PaymentSuccessView.as_view(), name='payment_success'),
    
    
    path('profile/', views.UserProfileView.as_view(), name='user_profile'),
    
    # Admin views 
    path('admin/dashboard/', views.AdminPetListView.as_view(), name='admin_pet_list'),
    path('admin/pet/add/', views.PetCreateView.as_view(), name='pet_add'),
    path('admin/pet/<int:pk>/edit/', views.PetUpdateView.as_view(), name='pet_edit'),
    path('admin/pet/<int:pk>/<str:status_type>/', views.PetMarkStatusView.as_view(), name='pet_mark_status'),
    path('admin/applications/', views.AdminAdoptionApplicationsView.as_view(), name='admin_adoption_applications'),
    path('admin/application/<int:pk>/<str:action>/', views.ApproveAdoptionView.as_view(), name='approve_adoption'),

    

    path('admin/orders/', views.AdminOrderListView.as_view(), name='admin_orders'),
    path('admin/user/<int:user_id>/', views.AdminUserProfileView.as_view(), name='admin_user_profile'),

    path('admin/sales/',views. AdminSalesView.as_view(), name='admin_sales'),

    path("admin/sales/<int:pk>/deliver/",views.MarkDeliveredView.as_view(), name="mark_delivered"),

    path('my-orders/',views.BuyerDashboardView.as_view(), name='buyer_dashboard'),
    
    path("admin/pets/delete/<int:pk>/",views.PetDeleteView.as_view(), name="admin_pet_delete"),
]



