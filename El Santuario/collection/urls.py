from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .auth_views import register
from .password_views import CustomPasswordResetConfirmView

urlpatterns = [
    path('', views.home, name='home'),
    path('collection/', views.my_collection, name='my_collection'),
    path('add/', views.add_item, name='add_item'),
    path('edit/<int:item_id>/', views.edit_item, name='edit_item'),
    path('delete/<int:item_id>/', views.delete_item, name='delete_item'),
    path('sites/', views.sites, name='sites'),
    path('item/<int:item_id>/', views.item_detail, name='item_detail'),
    path('item/<int:item_id>/autocomplete/', views.autocomplete_info, name='autocomplete_info'),
    path('item/<int:item_id>/chapters/', views.manage_chapters, name='manage_chapters'),
    path('chapter/<int:chapter_id>/toggle/', views.toggle_chapter, name='toggle_chapter'),
    path('chapter/<int:chapter_id>/edit/', views.edit_chapter, name='edit_chapter'),
    path('tickets/create/', views.create_ticket, name='create_ticket'),
    path('tickets/', views.my_tickets, name='my_tickets'),
    path('support/tickets/', views.admin_tickets, name='admin_tickets'),
    path('support/tickets/<int:ticket_id>/', views.respond_ticket, name='respond_ticket'),
    path('support/logs/', views.activity_logs, name='activity_logs'),
    path('support/logs/export-pdf/', views.export_logs_pdf, name='export_logs_pdf'),
    path('support/backup/', views.backup_database, name='backup_database'),
    path('support/backup/restore/', views.restore_backup, name='restore_backup'),
    path('support/backup/management/', views.backup_management, name='backup_management'),
    path('subscription/create/<str:plan>/', views.create_subscription_ticket, name='create_subscription_ticket'),
    path('subscription/my-tickets/', views.my_subscription_tickets, name='my_subscription_tickets'),
    path('subscription/ticket/<int:ticket_id>/', views.subscription_ticket_detail, name='subscription_ticket_detail'),
    path('subscription/admin/', views.admin_subscription_tickets, name='admin_subscription_tickets'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('register/', register, name='register'),
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='registration/password_reset.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='registration/password_reset_done.html'), name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', CustomPasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html'), name='password_reset_confirm'),
    path('password-reset-complete/', auth_views.PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'), name='password_reset_complete'),
]
