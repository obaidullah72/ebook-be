from django.db import models
from django.conf import settings
from django.utils import timezone


class Order(models.Model):
    class PaymentMethod(models.TextChoices):
        COD = "COD", "Cash on Delivery"
        EASYPAISA = "EASYPAISA", "Easypaisa"
        JAZZCASH = "JAZZCASH", "JazzCash"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PENDING_VERIFICATION = "pending_verification", "Pending Verification"
        PAID = "paid", "Paid"
        REJECTED = "rejected", "Rejected"
        CANCELLED = "cancelled", "Cancelled"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders"
    )
    books = models.ManyToManyField("book.Book", related_name="orders")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices,
        default=PaymentMethod.COD
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    transaction_id = models.CharField(max_length=255, blank=True, null=True)
    receipt = models.FileField(upload_to="receipts/", blank=True, null=True)
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.id} by {self.user.username} - Rs. {self.total_amount}"
