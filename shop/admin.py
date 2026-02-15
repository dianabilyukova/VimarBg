from django.contrib import admin
from .models import Category, Product, ProductImage

# Register your models here.

class ProductImageInLine(admin.TabularInline):
    model = ProductImage
    extra = 1

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("name", "description", "short_description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductImageInLine]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)

admin.site.register(ProductImage)
