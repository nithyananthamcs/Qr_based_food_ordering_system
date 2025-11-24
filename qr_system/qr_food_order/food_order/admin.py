from django.contrib import admin
from .models import Table, Category, MenuItem, Order, OrderItem


@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ('name', 'token', 'is_active', 'qr_code_image')
    readonly_fields = ('token', 'qr_code')
    search_fields = ('name', 'token')
    
    def qr_code_image(self, obj):
        if obj.qr_code:
            return f'<img src="{obj.qr_code.url}" width="80" />'
        return "-"
    qr_code_image.allow_tags = True
    qr_code_image.short_description = "QR Code"



@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)



@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price')
    list_filter = ('category',)
    search_fields = ('name', 'description')



class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1
    readonly_fields = ('subtotal',)



@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'table', 'total_amount', 'is_completed', 'created_at')
    list_filter = ('is_completed', 'created_at')
    inlines = [OrderItemInline]