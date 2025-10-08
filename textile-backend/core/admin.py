from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Supplier, Textile, Order, Sale, Payment


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'role', 'first_name', 'last_name', 'is_active')
    list_filter = ('role', 'is_active', 'is_staff', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('role', 'phone', 'address')}),
    )
    
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Additional Info', {'fields': ('role', 'phone', 'address')}),
    )


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact_email', 'phone', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'contact_email')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Textile)
class TextileAdmin(admin.ModelAdmin):
    list_display = ('name', 'type', 'price', 'quantity', 'supplier', 'is_in_stock', 'created_at')
    list_filter = ('type', 'supplier', 'created_at')
    search_fields = ('name', 'type', 'supplier__name')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('price', 'quantity')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'textile', 'quantity', 'status', 'total_cost', 'order_date')
    list_filter = ('status', 'order_date')
    search_fields = ('textile__name',)
    readonly_fields = ('order_date', 'updated_at', 'total_cost')
    list_editable = ('status',)


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'textile', 'quantity', 'total_price', 'status', 'sale_date')
    list_filter = ('status', 'sale_date')
    search_fields = ('user__username', 'textile__name')
    readonly_fields = ('sale_date', 'updated_at', 'total_price')
    list_editable = ('status',)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'sale', 'method', 'status', 'transaction_id', 'payment_date')
    list_filter = ('method', 'status', 'payment_date')
    search_fields = ('sale__user__username', 'transaction_id')
    readonly_fields = ('payment_date', 'updated_at')
