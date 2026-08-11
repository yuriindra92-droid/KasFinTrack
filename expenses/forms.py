from django import forms
from .models import ExpenseRequest


class ExpenseRequestForm(forms.ModelForm):

    class Meta:
        model = ExpenseRequest
        fields = ['customer_name', 'expense_name', 'amount', 'category']
        widgets = {
            'category': forms.Select(choices=[('operational', 'Operational'), ('business', 'Business'), ('miscellaneous', 'Miscellaneous')]),
        }


class AdminActionForm(forms.Form):
    remarks = forms.CharField(widget=forms.Textarea,
                              required=False, label='Remarks (optional)')
