from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.utils.decorators import method_decorator
from django.db import transaction
from django.contrib import messages
from django.core.mail import send_mail
from django.template.loader import render_to_string

from django.db.models import Q

from .models import Pet, Order, AdoptionApplication, UserProfile
from .forms import PetForm, UserProfileForm

import razorpay
import json


# Razorpay client
razorpay_client = razorpay.Client(
    auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
)


# ---------------- EMAIL ----------------
def send_sale_notification(order):
    html_message = render_to_string(
        "emails/purchase_confirmation.html",
        {
            "pet_name": order.pet.name,
            "order_id": order.id,
            "amount": order.amount,
            "buyer": order.user,
            "profile": order.user.userprofile,
        }
    )

    send_mail(
        f"Purchase Confirmed - {order.pet.name}",
        "Order confirmed",
        settings.DEFAULT_FROM_EMAIL,
        [order.user.email],
        html_message=html_message,
    )



@method_decorator(csrf_exempt, name="dispatch")
class PaymentSuccessView(LoginRequiredMixin, View):
    def post(self, request):
        data = json.loads(request.body)
        order = get_object_or_404(
            Order,
            razorpay_order_id=data["razorpay_order_id"]
        )

        razorpay_client.utility.verify_payment_signature(data)#

        with transaction.atomic():
            order.is_paid = True
            order.razorpay_payment_id = data["razorpay_payment_id"]
            order.save()

            order.pet.is_sold_or_adopted = True
            order.pet.save()

            send_sale_notification(order)

        return render(request, "payment_success.html", {
            "order": order,
            "pet": order.pet
        })


# ---------------- ADMIN MIXIN ----------------
class AdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_superuser

    def handle_no_permission(self):
        return redirect("login")


# ---------------- AUTH ----------------
class RegisterView(View):
    def get(self, request):
        return render(request, "registration/register.html", {
            "form": UserCreationForm()
        })

    def post(self, request):
        form = UserCreationForm(request.POST)
        if form.is_valid():
            login(request, form.save())
            return redirect("home")
        return render(request, "registration/register.html", {"form": form})


class UserProfileView(LoginRequiredMixin, View):
    def get(self, request):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        return render(request, "profile/user_profile.html", {
            "form": UserProfileForm(instance=profile),
            "profile": profile
        })

    def post(self, request):
        profile = get_object_or_404(UserProfile, user=request.user)
        form = UserProfileForm(request.POST, instance=profile)

        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated!")
            return redirect(request.GET.get("next", "user_profile"))

        return render(request, "profile/user_profile.html", {
            "form": form,
            "profile": profile
        })


# ---------------- PUBLIC ----------------
class PetListView(LoginRequiredMixin, View):
    def get(self, request):
        query = request.GET.get('q')

        pets = Pet.objects.filter(is_sold_or_adopted=False)

        if query:
            pets = pets.filter(
                Q(name__icontains=query) |
                Q(breed__icontains=query) |
                Q(species__icontains=query)
            )

        pets = pets.order_by('-created_at')

        return render(request, 'home.html', {
            'pets': pets,
            'search_query': query
        })
class PetDetailView(LoginRequiredMixin, View):
    def get(self, request, pk):
        pet = get_object_or_404(Pet, pk=pk)
        profile, _ = UserProfile.objects.get_or_create(user=request.user)

        context = {
            "pet": pet,
            "razorpay_key_id": settings.RAZORPAY_KEY_ID
        }

        if pet.status == Pet.SALE and not pet.is_sold_or_adopted:
            if not profile.phone_number or not profile.address:
                messages.warning(request, "Complete profile first")
                return redirect(f"/profile/?next={request.path}")

            order, _ = Order.objects.get_or_create(
                user=request.user,
                pet=pet,
                is_paid=False,
                defaults={"amount": pet.price}
            )

            if not order.razorpay_order_id:
                rzp = razorpay_client.order.create({
                    "amount": pet.display_price_paise,
                    "currency": "INR",
                    "receipt": f"pet_{pet.id}_user_{request.user.id}"
                })
                order.razorpay_order_id = rzp["id"]
                order.save()

            context["order"] = order

        if pet.status == Pet.ADOPTION:
            context["has_applied"] = AdoptionApplication.objects.filter(
                pet=pet,
                applicant=request.user
            ).exists()

        return render(request, "pet_detail.html", context)


class ApplyForAdoptionView(LoginRequiredMixin, View):
    def post(self, request, pk):
        pet = get_object_or_404(
            Pet,
            pk=pk,
            status=Pet.ADOPTION,
            is_sold_or_adopted=False
        )

        AdoptionApplication.objects.get_or_create(
            pet=pet,
            applicant=request.user,
            defaults={"reason": request.POST.get("reason")}
        )

        return render(request, "adoption_success.html", {"pet": pet})




# ---------------- ADMIN ----------------
class AdminPetListView(AdminRequiredMixin, View):
    def get(self, request):
        return render(request, "admin/pet_list.html", {
            "pets": Pet.objects.all()
        })


class PetCreateView(AdminRequiredMixin, View):
    def get(self, request):
        return render(request, "admin/pet_form.html", {
            "form": PetForm(),
            "action": "Add"
        })

    def post(self, request):
        form = PetForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("admin_pet_list")

        return render(request, "admin/pet_form.html", {
            "form": form,
            "action": "Add"
        })


class PetUpdateView(AdminRequiredMixin, View):
    def get(self, request, pk):
        pet = get_object_or_404(Pet, pk=pk)
        return render(request, "admin/pet_form.html", {
            "form": PetForm(instance=pet),
            "action": "Edit"
        })

    def post(self, request, pk):
        pet = get_object_or_404(Pet, pk=pk)
        form = PetForm(request.POST, request.FILES, instance=pet)

        if form.is_valid():
            form.save()
            return redirect("admin_pet_list")

        return render(request, "admin/pet_form.html", {
            "form": form,
            "action": "Edit"
        })
    
class PetDeleteView(AdminRequiredMixin, View):
    def post(self, request, pk):
        pet = get_object_or_404(Pet, pk=pk)

        if pet.is_sold_or_adopted:
            messages.error(request, " Cannot delete a sold or adopted pet.")
            return redirect("admin_pet_list")
        # if Order.objects.filter(pet=pet).exists() or AdoptionApplication.objects.filter(pet=pet).exists():
        #     messages.error(request, " Pet has orders or adoption requests.")
        #     return redirect("admin_pet_list")


        pet.delete()
        messages.success(request, " Pet deleted successfully.")
        return redirect("admin_pet_list")



class PetMarkStatusView(AdminRequiredMixin, View):
    def post(self, request, pk, status_type):
        pet = get_object_or_404(Pet, pk=pk)

        pet.is_sold_or_adopted = status_type == "mark_sold"
        pet.save()

        return redirect("admin_pet_list")


class AdminAdoptionApplicationsView(AdminRequiredMixin, View):
    def get(self, request):
        applications = AdoptionApplication.objects.filter(is_approved__isnull=True)
        return render(request, "admin/adoption_list.html", {
            "applications": applications
        })


class ApproveAdoptionView(AdminRequiredMixin, View):
    def post(self, request, pk, action):
        app = get_object_or_404(AdoptionApplication, pk=pk)

        if action == "approve":
            app.is_approved = True
            app.pet.is_sold_or_adopted = True
            app.pet.save()
        else:
            app.is_approved = False

        app.save()
        return redirect("admin_adoption_applications")


class AdminOrderListView(AdminRequiredMixin, View):
    def get(self, request):
        return render(request, "admin/order_list.html", {
            "orders": Order.objects.filter(is_paid=True)
        })


class AdminUserProfileView(AdminRequiredMixin, View):
    def get(self, request, user_id):
        profile = get_object_or_404(UserProfile, user__id=user_id)
        return render(request, "admin/user_profile.html", {"profile": profile})


class AdminSalesView(AdminRequiredMixin, View):
    def get(self, request):
        orders = Order.objects.filter(is_paid=True)
        return render(request, "admin/admin_sales.html", {"orders": orders})

    def post(self, request):
        order = get_object_or_404(Order, id=request.POST.get("order_id"))
        order.delivery_status = request.POST.get("status")
        order.save()
        messages.success(request, "Delivery status updated")
        return redirect("admin_sales")


class MarkDeliveredView(AdminRequiredMixin, View):
    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        order.delivery_status = "delivered"
        order.save()
        messages.success(request, "Marked as Delivered ")
        return redirect("admin_sales")


class BuyerDashboardView(LoginRequiredMixin, View):
    def get(self, request):
        return render(request, "buyer_dashboard.html", {
            "orders": Order.objects.filter(user=request.user).order_by("-created_at"),
            "adoptions": AdoptionApplication.objects.filter(
                applicant=request.user
            ).order_by("-applied_at")
        })
