from django.shortcuts import redirect
from django.contrib import messages


def role_required(allowed_roles):
    def decorator(view_func):

        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')

            # Superuser bypasses all checks
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            # Check profile role
            try:
                user_role = request.user.profile.role
            except:
                messages.error(request, 'Profile error. Contact admin.')
                return redirect('logout')

            if user_role in allowed_roles:
                return view_func(request, *args, **kwargs)
            else:
                messages.error(
                    request, 'You do not have permission to view this page.')
                return redirect('dashboard')
            return wrapper
    return decorator
