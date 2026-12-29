# mainapp/decorators.py

from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import redirect

def contractor_required(view_func):
    decorated_view_func = user_passes_test(
        lambda u: hasattr(u, 'contractor'),
        login_url='contractor_login'  # Make sure this URL name exists
    )(view_func)
    return decorated_view_func
