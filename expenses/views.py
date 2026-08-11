from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import ExpenseRequest
from .forms import ExpenseRequestForm, AdminActionForm
from .decorators import role_required

# ---------- DASHBOARD ROUTER ----------


@login_required
def dashboard(request):
    if request.user.is_superuser:
        return redirect('admin_dashboard')
    try:
        role = request.user.profile.role
        if role == 'admin':
            return redirect('admin_dashboard')
        elif role == 'accountant':
            return redirect('accountant_dashboard')
        else:
            return redirect('user_dashboard')
    except:
        messages.error(request, 'Profile not set. Contact admin.')
        return redirect('logout')

    # ---------- USER DASHBOARD ----------


@login_required
@role_required(['user'])
def user_dashboard(request):
    user_expenses = ExpenseRequest.objects.filter(
        user=request.user).order_by('-submission_date')

    if request.method == 'POST':
        form = ExpenseRequestForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            expense.save()
            messages.success(
                request, 'Expense request submitted successfully!')
            return redirect('user_dashboard')
        else:
            form = ExpenseRequestForm()

            context = {
                'expenses': user_expenses,
                'form': form,
            }
            return render(request, 'user_dashboard.html', context)

        # ---------- ADMIN DASHBOARD ----------


@login_required
@role_required(['admin'])
def admin_dashboard(request):
    # Pending requests for action
    pending_requests = ExpenseRequest.objects.filter(
        status='pending').order_by('-submission_date')

    # All requests (with optional filters)
    all_requests = ExpenseRequest.objects.all().order_by('-submission_date')

    # Handle Approve / Deny
    if request.method == 'POST':
        expense_id = request.POST.get('expense_id')
        action = request.POST.get('action')
        expense = get_object_or_404(ExpenseRequest, id=expense_id)

        form = AdminActionForm(request.POST)
        remarks = form.data.get('remarks', '')

        if action == 'approve':
            expense.approve(request.user, remarks)
            messages.success(request, f'Approved "{expense.expense_name}".')
        elif action == 'deny':
            expense.deny(request.user, remarks)
            messages.success(request, f'Denied "{expense.expense_name}".')
        else:
            messages.error(request, 'Invalid action.')

            return redirect('admin_dashboard')

        # Filter logic for viewing all requests
        status_filter = request.GET.get('status', '')
        category_filter = request.GET.get('category', '')
        if status_filter:
            all_requests = all_requests.filter(status=status_filter)
            if category_filter:
                all_requests = all_requests.filter(category=category_filter)

                context = {
                    'pending_requests': pending_requests,
                    'all_requests': all_requests,
                    'status_filter': status_filter,
                    'category_filter': category_filter,
                    'form': AdminActionForm(),
                }
                return render(request, 'admin_dashboard.html', context)

            # ---------- ACCOUNTANT DASHBOARD ----------


@login_required
@role_required(['accountant'])
def accountant_dashboard(request):
    all_requests = ExpenseRequest.objects.all().order_by('-submission_date')

    status_filter = request.GET.get('status', '')
    category_filter = request.GET.get('category', '')
    if status_filter:
        all_requests = all_requests.filter(status=status_filter)
        if category_filter:
            all_requests = all_requests.filter(category=category_filter)

            context = {
                'all_requests': all_requests,
                'status_filter': status_filter,
                'category_filter': category_filter,
            }
            return render(request, 'accountant_dashboard.html', context)

        # ---------- (Optional) DELETE REQUEST (User can delete pending) ----------


@login_required
def delete_request(request, pk):
    expense = get_object_or_404(ExpenseRequest, id=pk, user=request.user)
    if expense.status == 'pending':
        expense.delete()
        messages.success(request, 'Request deleted.')
    else:
        messages.error(
            request, 'Cannot delete a request that is already processed.')
        return redirect('user_dashboard')
