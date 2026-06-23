import razorpay
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.utils.decorators import method_decorator

from .forms import *
from .models import *


def home(request):
    return render(request, "home.html")


class CategoryView(View):
    def get(self, request, val):
        art = Art.objects.filter(category=val)
        title = art.values("title")
        return render(request, "category.html", locals())


class ProductDetails(View):
    def get(self, request, pk):
        art = get_object_or_404(Art, pk=pk)
        return render(request, "product-details.html", locals())


def aboutus(request):
    return render(request, "aboutus.html")


def contactus(request):
    return render(request, "contactus.html")


@login_required(login_url="/login")
def add_to_cart(request):
    art_id = request.GET.get("art_id")
    if not art_id:
        messages.warning(request, "Invalid product.")
        return redirect("home")

    art = get_object_or_404(Art, id=art_id)
    cart_item, created = Cart.objects.get_or_create(
        user=request.user, art=art, defaults={"quantity": 1}
    )
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return redirect("showcart")


@login_required(login_url="/login")
def show_cart(request):
    cart = Cart.objects.filter(user=request.user)
    amount = sum(item.quantity * item.art.discount_price for item in cart)
    totalamount = amount + 40
    return render(request, "addtocart.html", locals())


class CustomerRegister(View):
    def get(self, request):
        form = CustomerRegistrationForm()
        return render(request, "signup.html", locals())

    def post(self, request):
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Congratulation!  User Register Successfully ")
        else:
            messages.warning(request, "Invalid Input Data ")
        return render(request, "signup.html", locals())


@method_decorator(login_required(login_url="/login"), name="dispatch")
class ProfileView(View):
    def get(self, request):
        form = CustomerProfileForm()
        return render(request, "profile.html", locals())

    def post(self, request):
        form = CustomerProfileForm(request.POST)
        if form.is_valid():
            Customer.objects.create(
                user=request.user,
                name=form.cleaned_data["name"],
                locality=form.cleaned_data["locality"],
                mobile=form.cleaned_data["mobile"],
                city=form.cleaned_data["city"],
                state=form.cleaned_data["state"],
                pincode=form.cleaned_data["pincode"],
            )
            messages.success(request, "Congratulations Profile Save Successfully")
        else:
            messages.warning(request, "Invalid Input Data ")

        return render(request, "profile.html", locals())


@login_required(login_url="/login")
def address(request):
    add = Customer.objects.filter(user=request.user)
    return render(request, "address.html", locals())


@method_decorator(login_required(login_url="/login"), name="dispatch")
class UpdateAddress(View):
    def get(self, request, pk):
        add = get_object_or_404(Customer, pk=pk, user=request.user)
        form = CustomerProfileForm(instance=add)
        return render(request, "updateaddress.html", locals())

    def post(self, request, pk):
        add = get_object_or_404(Customer, pk=pk, user=request.user)
        form = CustomerProfileForm(request.POST, instance=add)
        if form.is_valid():
            form.save()
            messages.success(request, "Congratulations! Profile Updated Successfully")
        else:
            messages.warning(request, "Invalid Input Data")
        return redirect("address")


@login_required(login_url="/login")
def plus_cart(request):
    if request.method != "GET":
        return JsonResponse({"error": "Method not allowed"}, status=405)

    art_id = request.GET.get("art_id")
    if not art_id:
        return JsonResponse({"error": "art_id parameter is missing"}, status=400)

    cart = get_object_or_404(Cart, art_id=art_id, user=request.user)
    cart.quantity += 1
    cart.save()
    cart_items = Cart.objects.filter(user=request.user)
    amount = sum(item.quantity * item.art.discount_price for item in cart_items)
    total_amount = amount + 40
    return JsonResponse(
        {"quantity": cart.quantity, "amount": amount, "totalamount": total_amount}
    )


@login_required(login_url="/login")
def minus_cart(request):
    if request.method != "GET":
        return JsonResponse({"error": "Method not allowed"}, status=405)

    art_id = request.GET.get("art_id")
    if not art_id:
        return JsonResponse({"error": "art_id parameter is missing"}, status=400)

    cart = get_object_or_404(Cart, art_id=art_id, user=request.user)
    if cart.quantity <= 1:
        cart.delete()
        quantity = 0
    else:
        cart.quantity -= 1
        cart.save()
        quantity = cart.quantity

    cart_items = Cart.objects.filter(user=request.user)
    amount = sum(item.quantity * item.art.discount_price for item in cart_items)
    totalamount = amount + 40
    return JsonResponse(
        {"quantity": quantity, "amount": amount, "totalamount": totalamount}
    )


@login_required(login_url="/login")
def remove_cart(request):
    if request.method != "GET":
        return JsonResponse({"error": "Method not allowed"}, status=405)

    art_id = request.GET.get("art_id")
    if not art_id:
        return JsonResponse({"error": "art_id parameter is missing"}, status=400)

    cart = get_object_or_404(Cart, art_id=art_id, user=request.user)
    cart.delete()
    cart_items = Cart.objects.filter(user=request.user)
    amount = sum(item.quantity * item.art.discount_price for item in cart_items)
    totalamount = amount + 40
    return JsonResponse({"amount": amount, "totalamount": totalamount})


@method_decorator(login_required(login_url="/login"), name="dispatch")
class checkout(View):
    def get(self, request):
        user = request.user
        add = Customer.objects.filter(user=user)
        cart_items = Cart.objects.filter(user=user)

        if not cart_items.exists():
            messages.warning(request, "Your cart is empty.")
            return redirect("showcart")

        if not add.exists():
            messages.warning(request, "Please add a shipping address before checkout.")
            return redirect("profile")

        famount = sum(p.quantity * p.art.discount_price for p in cart_items)
        totalamount = famount + 40
        razoramount = int(totalamount * 100)
        order_id = None

        try:
            client = razorpay.Client(
                auth=(settings.RAZOR_KEY_ID, settings.RAZOR_KEY_SECRET)
            )
            payment_response = client.order.create(
                {
                    "amount": razoramount,
                    "currency": "INR",
                    "receipt": f"order_{user.id}_{Payment.objects.count() + 1}",
                }
            )
            order_id = payment_response["id"]
            order_status = payment_response["status"]
            if order_status == "created":
                Payment.objects.create(
                    user=user,
                    amount=totalamount,
                    razorpay_order_id=order_id,
                    razorpay_payment_status=order_status,
                )
        except Exception:
            messages.error(request, "Unable to start payment. Please try again later.")
            return redirect("showcart")

        razorpay_key_id = settings.RAZOR_KEY_ID
        return render(request, "checkout.html", locals())


@login_required(login_url="/login")
def payment_done(request):
    order_id = request.GET.get("order_id")
    payment_id = request.GET.get("payment_id")
    cust_id = request.GET.get("cust_id")

    if not all([order_id, payment_id, cust_id]):
        messages.error(request, "Invalid payment response.")
        return redirect("showcart")

    customer = get_object_or_404(Customer, id=cust_id, user=request.user)
    payment = get_object_or_404(
        Payment, razorpay_order_id=order_id, user=request.user, paid=False
    )

    payment.paid = True
    payment.razorpay_payment_id = payment_id
    payment.save()

    cart = Cart.objects.filter(user=request.user)
    for item in cart:
        OrderPlaced.objects.create(
            user=request.user,
            customer=customer,
            art=item.art,
            quantity=item.quantity,
            payment=payment,
        )
        item.delete()

    messages.success(request, "Payment successful! Your order has been placed.")
    return redirect("home")


def custHome(request):
    return render(request, "home.html")
