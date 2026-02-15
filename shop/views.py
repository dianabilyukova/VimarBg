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
            Q(name__icontains = q) |
            Q(short_description_icontains = q) |
            Q(description_icontains = q)
            )
        
    products = products_qs.order_by("-created_at")[:12]
    return render(request, "shop/home.html", {"categories": categories, "products": products, "q": q})

# def category_list(request):
#     categories = Category.objects.all()
#     return render(request, "shop/category_list.html", {"categories": categories})

def category_list(request):
    categories = (
        Category.objects
        .annotate(product_count=Count("products", filter=Q(products__is_active=True)))
        .order_by("name")
    )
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

    paginator = Paginator(qs, 12) # 12 продукта на страница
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
            body = (
                f"Име: {name}\n"
                f"Телефон: {phone}\n"
                f"Продукт: {product.name}\n"
                f"Линк: http://127.0.0.1:8000/product/{product.slug}/\n\n"
                f"Съобщение:\n{message}\n"
            )

            send_mail(
                subject=subject,
                message=body,
                from_email=getattr(settings, "DEFAULT_FROM_EMAIL", None),
                recipient_list=["vimarbulgaria@gmail.com"],
                fail_silently=False,
            )

            messages.success(request, "Запитването е изпратено успешно! Ще се свържем с вас.")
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

def contact(request):
    return render(request, "shop/contact.html")

