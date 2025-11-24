from django.db import models
from django.core.files import File
from io import BytesIO
import qrcode
from django.utils import timezone 
import uuid


class Table(models.Model):
    name = models.CharField(max_length=100)
    token = models.CharField(max_length=10, unique=True,blank=True)
    qr_code = models.ImageField(upload_to='qr_codes', blank=True)
    is_active = models.BooleanField(default=True)

    def _str_(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.token:
            self.token = uuid.uuid4().hex[:10]  
        lan_ip = "192.168.1.17"  
        url = f"http://{lan_ip}:8000/menu/{self.token}/"

        qr_image = qrcode.make(url)
        qr_offset = BytesIO()
        qr_image.save(qr_offset, 'PNG')
        qr_offset.seek(0)
        self.qr_code.save(f'{self.name}_qr.png', File(qr_offset), save=False)

        super().save(*args, **kwargs)


class Category(models.Model):
    name = models.CharField(max_length=100)

    def _str_(self):
        return self.name


class MenuItem(models.Model):
    name = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.CASCADE,related_name='items')  
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    image = models.ImageField(upload_to='menu_images', null=True, blank=True)

    def _str_(self):
        return self.name


class Order(models.Model):
    table = models.ForeignKey(Table, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=8, decimal_places=2)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)  

    def _str_(self):
        return f"Order #{self.id} - Table {self.table.name}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    subtotal = models.DecimalField(max_digits=8, decimal_places=2)

    def _str_(self):
        return f"{self.menu_item.name} x {self.quantity}" 
