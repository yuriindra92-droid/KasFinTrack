from django.contrib import admin
from .models import UserProfile, ExpenseRequest

admin.site.register(UserProfile)
admin.site.register(ExpenseRequest)
