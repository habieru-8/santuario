from django.contrib import admin
from .models import Item, Site, Category, Chapter, Ticket, ActivityLog, TicketMessage, UserProfile, SubscriptionTicket, SubscriptionMessage

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'type']
    list_filter = ['type']

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['title', 'type', 'user', 'status', 'rating', 'total_chapters', 'created_at']
    list_filter = ['type', 'status', 'rating']
    search_fields = ['title', 'notes']

@admin.register(Chapter)
class ChapterAdmin(admin.ModelAdmin):
    list_display = ['item', 'number', 'title', 'watched', 'watched_date']
    list_filter = ['watched']
    search_fields = ['item__title', 'title']

@admin.register(Site)
class SiteAdmin(admin.ModelAdmin):
    list_display = ['name', 'type', 'url']
    list_filter = ['type']
    search_fields = ['name', 'description']

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ['subject', 'user', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['subject', 'message', 'user__username']

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'username', 'action', 'details']
    list_filter = ['action', 'timestamp']
    search_fields = ['username', 'details']
    readonly_fields = ['user', 'username', 'action', 'details', 'timestamp']

@admin.register(TicketMessage)
class TicketMessageAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'user', 'created_at']
    list_filter = ['created_at']
    search_fields = ['message', 'user__username']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'plan']
    list_filter = ['plan']
    search_fields = ['user__username']

@admin.register(SubscriptionTicket)
class SubscriptionTicketAdmin(admin.ModelAdmin):
    list_display = ['user', 'plan', 'status', 'created_at']
    list_filter = ['plan', 'status', 'created_at']
    search_fields = ['user__username']

@admin.register(SubscriptionMessage)
class SubscriptionMessageAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'user', 'created_at']
    list_filter = ['created_at']
    search_fields = ['message', 'user__username']
