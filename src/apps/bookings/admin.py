from django.contrib import admin

from .models import Order, OrderItem, PaymentTransaction


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("name", "location_label", "pandit_label", "quantity", "unit_price", "line_total")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("booking_id", "full_name", "phone", "total", "status", "payment_method", "created_at")
    list_filter = ("status", "payment_method", "created_at")
    search_fields = ("booking_id", "full_name", "email", "phone")
    readonly_fields = ("booking_id", "created_at")
    inlines = [OrderItemInline]


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ("order", "gateway_order_id", "gateway_payment_id", "amount_paise", "currency", "status", "created_at")
    list_filter = ("status", "currency", "created_at")
    search_fields = ("order__booking_id", "gateway_order_id", "gateway_payment_id")
    readonly_fields = ("order", "gateway_order_id", "gateway_payment_id", "amount_paise", "currency", "status", "created_at", "updated_at")

    def has_add_permission(self, request):
        return False
