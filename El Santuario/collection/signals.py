from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import ActivityLog

@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    ActivityLog.objects.create(user=user, username=user.username, action='login', details='Inició sesión')

@receiver(user_logged_out)
def log_user_logout(sender, request, user, **kwargs):
    if user:
        ActivityLog.objects.create(user=user, username=user.username, action='logout', details='Cerró sesión')

@receiver(post_save, sender=User)
def log_user_created(sender, instance, created, **kwargs):
    if created:
        ActivityLog.objects.create(user=instance, username=instance.username, action='register', details='Usuario registrado')
