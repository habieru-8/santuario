from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):
    TYPES = [
        ('anime', 'Anime'),
        ('manga', 'Manga'),
        ('movie', 'Película'),
    ]
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=TYPES)
    
    def __str__(self):
        return f"{self.name} ({self.get_type_display()})"
    
    class Meta:
        verbose_name_plural = "Categorías"

class Item(models.Model):
    TYPES = [
        ('anime', 'Anime'),
        ('manga', 'Manga'),
        ('movie', 'Película'),
    ]
    STATUS = [
        ('watching', 'Viendo'),
        ('completed', 'Completado'),
        ('plan_to_watch', 'Planeo ver'),
        ('dropped', 'Abandonado'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='items')
    title = models.CharField(max_length=300)
    type = models.CharField(max_length=20, choices=TYPES)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default='plan_to_watch')
    rating = models.IntegerField(null=True, blank=True, choices=[(i, i) for i in range(1, 11)])
    image = models.ImageField(upload_to='items/', blank=True, null=True)
    notes = models.TextField(blank=True)
    total_chapters = models.IntegerField(default=0, help_text="Total de capítulos/episodios")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.title} ({self.get_type_display()})"
    
    class Meta:
        ordering = ['-created_at']

class Chapter(models.Model):
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='chapters')
    number = models.IntegerField()
    title = models.CharField(max_length=300, blank=True)
    watched = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    watched_date = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.item.title} - Cap {self.number}"
    
    class Meta:
        ordering = ['number']
        unique_together = ['item', 'number']

class Site(models.Model):
    name = models.CharField(max_length=200)
    url = models.URLField()
    description = models.TextField(blank=True)
    type = models.CharField(max_length=20, choices=Item.TYPES)
    logo = models.ImageField(upload_to='sites/', blank=True, null=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Sitio"
        verbose_name_plural = "Sitios"

class Ticket(models.Model):
    STATUS_CHOICES = [
        ('open', 'Abierto'),
        ('in_progress', 'En progreso'),
        ('closed', 'Cerrado'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tickets')
    subject = models.CharField(max_length=300)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.subject} - {self.user.username}"
    
    class Meta:
        ordering = ['-created_at']

class TicketMessage(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='messages')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.ticket.subject}"
    
    class Meta:
        ordering = ['created_at']

class ActivityLog(models.Model):
    ACTION_CHOICES = [
        ('login', 'Inicio de sesión'),
        ('logout', 'Cierre de sesión'),
        ('register', 'Registro'),
        ('add_item', 'Agregó item'),
        ('edit_item', 'Editó item'),
        ('delete_item', 'Eliminó item'),
        ('view_item', 'Vio item'),
        ('create_ticket', 'Creó ticket'),
        ('password_change', 'Cambió contraseña'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    username = models.CharField(max_length=150)
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    details = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.username} - {self.get_action_display()} - {self.timestamp}"
    
    class Meta:
        ordering = ['-timestamp']

class UserProfile(models.Model):
    PLAN_CHOICES = [
        ('free', 'Gratis - 5 items'),
        ('basic', 'Básico - 20 items ($1)'),
        ('pro', 'Pro - 50 items ($3)'),
        ('unlimited', 'Ilimitado ($8)'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='shrine_profile')
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, default='free')
    
    def get_item_limit(self):
        limits = {
            'free': 5,
            'basic': 20,
            'pro': 50,
            'unlimited': None
        }
        return limits.get(self.plan, 5)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_plan_display()}"

class SubscriptionTicket(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('in_progress', 'En progreso'),
        ('approved', 'Aprobado'),
        ('rejected', 'Rechazado'),
    ]
    
    PLAN_CHOICES = [
        ('basic', 'Básico - $1'),
        ('pro', 'Pro - $3'),
        ('unlimited', 'Ilimitado - $8'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscription_tickets')
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_plan_display()} - {self.get_status_display()}"
    
    class Meta:
        ordering = ['-created_at']

class SubscriptionMessage(models.Model):
    ticket = models.ForeignKey(SubscriptionTicket, on_delete=models.CASCADE, related_name='messages')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.ticket.id}"
    
    class Meta:
        ordering = ['created_at']
