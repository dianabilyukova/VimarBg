from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import render, redirect
from django.contrib import messages
from django.shortcuts import render, get_object_or_404
from .models import Category, Product
from django.db.models import Q
from django.core.paginator import Paginator
from django.db.models import Count, Q

from django.shortcuts import render, get_object_or_404, redirect
from django.core.mail import send_mail
from django.contrib import messages
from django.conf import settings

from .models import Product
from .forms import InquiryForm


def home(request):
    q = (request.GET.get("q") or "").strip()
    categories = Category.objects.all()

    products_qs = Product.objects.filter(is_active=True)
    if q:
        products_qs = products_qs.filter(
            Q(name__icontains=q)
            | Q(short_description__icontains=q)
            | Q(description__icontains=q)
        )

    products = products_qs.order_by("-created_at")[:12]
    return render(
        request,
        "shop/home.html",
        {"categories": categories, "products": products, "q": q},
    )


# def category_list(request):
#     categories = Category.objects.all()
#     return render(request, "shop/category_list.html", {"categories": categories})


def category_list(request):
    categories = Category.objects.annotate(
        product_count=Count("products", filter=Q(products__is_active=True))
    ).order_by("name")
    return render(request, "shop/category_list.html", {"categories": categories})


def product_list(request, slug):
    category = get_object_or_404(Category, slug=slug)
    sort = request.GET.get("sort", "new")

    qs = category.products.filter(is_active=True)
    if sort == "price_asc":
        qs = qs.order_by("price", "-created_at")
    elif sort == "price_desc":
        qs = qs.order_by("-price", "-created_at")
    else:
        qs = qs.order_by("-created_at")

    paginator = Paginator(qs, 12)  # 12 продукта на страница
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "shop/product_list.html",
        {"category": category, "page_obj": page_obj, "sort": sort},
    )


# def product_detail(request, slug):
#     product = get_object_or_404(Product, slug=slug, is_active=True)
#     gallery = product.images.all()
#     return render(request, "shop/product_detail.html", {"product": product, "gallery": gallery})


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    gallery = product.images.all()

    if request.method == "POST":
        form = InquiryForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data["name"]
            phone = form.cleaned_data["phone"]
            message = form.cleaned_data["message"]

            subject = f"Запитване за: {product.name}"

            link = request.build_absolute_url()

            body = (
                f"Име: {name}\n"
                f"Телефон: {phone}\n"
                f"Продукт: {product.name}\n"
                f"Линк: {link}/\n\n"
                f"Съобщение:\n{message}\n"
            )

            send_mail(
                subject=subject,
                message=body,
                from_email=settings.DEFAULT_FROM_EMAIL or settings.EMAIL_HOST_USER,
                recipient_list=[settings.EMAIL_HOST_USER],
                fail_silently=False,
            )

            messages.success(
                request, "Запитването е изпратено успешно! Ще се свържем с вас."
            )
            return redirect("shop:product_detail", slug=product.slug)
        else:
            messages.error(request, "Моля, попълни коректно всички полета.")
    else:
        form = InquiryForm()

    return render(
        request,
        "shop/product_detail.html",
        {"product": product, "gallery": gallery, "form": form},
    )


# def contact(request):
#     if request.method == "POST":
#         name = request.POST.get("name", "").strip()
#         phone = request.POST.get("phone", "").strip()
#         email = request.POST.get("email", "").strip()
#         message = request.POST.get("message", "").strip()

#         if not message:
#             messages.error(request, "Моля, напиши съобщение.")
#             return redirect("shop:contact")

#         subject = f"Запитване от сайта (Контакти): {name or 'без име'}"
#         body = (
#             f"Име: {name}\n"
#             f"Телефон: {phone}\n"
#             f"Имейл: {email}\n\n"
#             f"Съобщение:\n{message}\n"
#         )

#         send_mail(
#             subject,
#             body,
#             settings.DEFAULT_FROM_EMAIL or settings.EMAIL_HOST_USER,
#             [settings.EMAIL_HOST_USER],
#             fail_silently=False,
#         )


#         messages.success(request, "Запитването е изпратено успешно! Ще се свържем с вас.")
#         return redirect("shop:contact")

#     return render(request, "shop/contact.html")


def contact(request):
    if request.method == "POST":
        form = InquiryForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data["name"]
            phone = form.cleaned_data["phone"]
            message = form.cleaned_data["message"]

            subject = f"Запитване от сайта (Контакти): {name or 'без име'}"
            body = f"Име: {name}\n" f"Телефон: {phone}\n\n" f"Съобщение:\n{message}\n"

            # ако не са настроени email променливите – да кажем истината на екрана
            if not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD:
                messages.error(
                    request,
                    "Липсват EMAIL настройки (.env). Формата е получена, но не може да изпрати имейл.",
                )
                return redirect("shop:contact")

            try:
                send_mail(
                    subject,
                    body,
                    settings.DEFAULT_FROM_EMAIL or settings.EMAIL_HOST_USER,
                    [settings.EMAIL_HOST_USER],
                    fail_silently=False,
                )
                messages.success(
                    request, "Запитването е изпратено успешно! Ще се свържем с вас."
                )
                return redirect("shop:contact")
            except Exception as e:
                messages.error(request, f"Грешка при изпращане на имейл: {e}")
                return redirect("shop:contact")
        else:
            messages.error(request, "Моля, попълни коректно всички полета.")
    else:
        form = InquiryForm()

    return render(request, "shop/contact.html", {"form": form})
