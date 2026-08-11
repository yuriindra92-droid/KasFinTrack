from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

CATEGORY_CHOICES = (
    ('operational', 'Operational'),
    ('business', 'Business'),
    ('miscellaneous', 'Miscellaneous'),
)

STATUS_CHOICES = (
    ('pending', 'Pending'),
    ('approved', 'Approved'),
    ('denied', 'Denied'),
)

ROLE_CHOICES = (
    ('admin', 'Administrator'),
    ('user', 'User'),
    ('accountant', 'Accountant'),
)


class UserProfile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(
        max_length=20, choices=ROLE_CHOICES, default='user')

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"


class ExpenseRequest(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='expenses')
    customer_name = models.CharField(max_length=255)
    expense_name = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='pending')
    submission_date = models.DateTimeField(auto_now_add=True)
    admin_remarks = models.TextField(blank=True, null=True)
    approved_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='approved_requests'
    )
    approved_date = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.expense_name} - {self.user.username} ({self.status})"

    def approve(self, admin_user, remarks=None):
        self.status = 'approved'
        self.approved_by = admin_user
        self.approved_date = timezone.now()
        if remarks:
            self.admin_remarks = remarks
            self.save()

    def deny(self, admin_user, remarks=None):
        self.status = 'denied'
        self.approved_by = admin_user
        self.approved_date = timezone.now()
        if remarks:
            self.admin_remarks = remarks
            self.save()
