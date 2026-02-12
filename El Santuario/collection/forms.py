from django import forms
from .models import Item, Chapter, Ticket

class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ['title', 'type', 'status', 'rating', 'image', 'notes', 'total_chapters']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Título'}),
            'type': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'rating': forms.Select(attrs={'class': 'form-select'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notas personales...'}),
            'total_chapters': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Número de capítulos'}),
        }
        labels = {
            'title': 'Título',
            'type': 'Tipo',
            'status': 'Estado',
            'rating': 'Calificación',
            'image': 'Imagen',
            'notes': 'Notas',
            'total_chapters': 'Total de capítulos',
        }

class ChapterForm(forms.ModelForm):
    class Meta:
        model = Chapter
        fields = ['title', 'notes', 'watched']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Título del capítulo'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Comentarios...'}),
            'watched': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'title': 'Título',
            'notes': 'Comentarios',
            'watched': 'Visto',
        }

class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['subject', 'message']
        widgets = {
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Asunto'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Describe tu problema o sugerencia...'}),
        }
        labels = {
            'subject': 'Asunto',
            'message': 'Mensaje',
        }
