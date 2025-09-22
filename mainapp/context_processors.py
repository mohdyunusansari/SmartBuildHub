from .models import Homeowner

def homeowner_context(request):
    if request.user.is_authenticated:
        try:
            homeowner = Homeowner.objects.get(user=request.user)
            return {'homeowner': homeowner}
        except Homeowner.DoesNotExist:
            return {}
    return {}
