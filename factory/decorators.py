from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from django.shortcuts import redirect

def is_admin(user):
    return user.is_authenticated and (user.is_superuser or user.groups.filter(name='Admin').exists())

def is_manager(user):
    return user.is_authenticated and (user.is_superuser or user.groups.filter(name__in=['Admin', 'Manager']).exists())

def is_employee(user):
    return user.is_authenticated

def role_required(allowed_roles=[]):
    def decorator(view_func):
        def wrap(request, *args, **kwargs):
            if not request.user.is_authenticated:
                from django.contrib.auth.views import redirect_to_login
                return redirect_to_login(request.get_full_path())
            
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            
            if request.user.groups.filter(name__in=allowed_roles).exists():
                return view_func(request, *args, **kwargs)
            else:
                messages.error(request, 'Ошибка доступа: у вас нет нужных прав для этой операции.')
                return redirect('dashboard')
        return wrap
    return decorator
