from django.contrib.auth.views import PasswordResetConfirmView
from django.urls import reverse_lazy
from .models import ActivityLog

class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    success_url = reverse_lazy('password_reset_complete')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        user = form.user
        ActivityLog.objects.create(user=user, username=user.username, action='password_change', details='Cambió contraseña')
        return response
