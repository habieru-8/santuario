from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Item, Site, Category, Chapter, Ticket, ActivityLog, TicketMessage, UserProfile, SubscriptionTicket, SubscriptionMessage
from .forms import ItemForm, ChapterForm, TicketForm
from django.utils import timezone
from .autocomplete import autocomplete_item
from django.http import JsonResponse

def home(request):
    if request.user.is_authenticated:
        items = Item.objects.filter(user=request.user)[:12]
    else:
        items = []
    
    context = {'items': items}
    return render(request, 'collection/home.html', context)

@login_required
def my_collection(request):
    type_filter = request.GET.get('type')
    status_filter = request.GET.get('status')
    
    items = Item.objects.filter(user=request.user)
    
    if type_filter:
        items = items.filter(type=type_filter)
    if status_filter:
        items = items.filter(status=status_filter)
    
    context = {
        'items': items,
        'type_filter': type_filter,
        'status_filter': status_filter,
    }
    return render(request, 'collection/my_collection.html', context)

@login_required
def add_item(request):
    # Verificar límite de items
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    item_limit = profile.get_item_limit()
    current_count = Item.objects.filter(user=request.user).count()
    
    if request.method == 'POST':
        if item_limit and current_count >= item_limit:
            messages.error(request, 'Has alcanzado el límite de items')
            return redirect('add_item')
        
        form = ItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.user = request.user
            item.save()
            ActivityLog.objects.create(user=request.user, username=request.user.username, action='add_item', details=f'Agregó: {item.title}')
            messages.success(request, '¡Item agregado a tu colección!')
            return redirect('my_collection')
    else:
        form = ItemForm()
    
    context = {
        'form': form,
        'current_count': current_count,
        'limit': item_limit,
        'profile': profile,
        'limit_reached': item_limit and current_count >= item_limit
    }
    return render(request, 'collection/add_item.html', context)

@login_required
def edit_item(request, item_id):
    item = get_object_or_404(Item, id=item_id, user=request.user)
    
    if request.method == 'POST':
        form = ItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            ActivityLog.objects.create(user=request.user, username=request.user.username, action='edit_item', details=f'Editó: {item.title}')
            messages.success(request, '¡Item actualizado!')
            return redirect('my_collection')
    else:
        form = ItemForm(instance=item)
    
    context = {'form': form, 'item': item}
    return render(request, 'collection/edit_item.html', context)

@login_required
def delete_item(request, item_id):
    item = get_object_or_404(Item, id=item_id, user=request.user)
    title = item.title
    item.delete()
    ActivityLog.objects.create(user=request.user, username=request.user.username, action='delete_item', details=f'Eliminó: {title}')
    messages.success(request, 'Item eliminado')
    return redirect('my_collection')

def sites(request):
    type_filter = request.GET.get('type')
    sites = Site.objects.all()
    
    if type_filter:
        sites = sites.filter(type=type_filter)
    
    context = {'sites': sites, 'type_filter': type_filter}
    return render(request, 'collection/sites.html', context)

@login_required
def item_detail(request, item_id):
    item = get_object_or_404(Item, id=item_id, user=request.user)
    chapters = item.chapters.all()
    
    # Obtener sitios de streaming si existen en sesión
    streaming_sites = request.session.get(f'streaming_{item_id}', [])
    
    ActivityLog.objects.create(user=request.user, username=request.user.username, action='view_item', details=f'Vio: {item.title}')
    
    context = {
        'item': item,
        'chapters': chapters,
        'streaming_sites': streaming_sites
    }
    return render(request, 'collection/item_detail.html', context)

@login_required
def manage_chapters(request, item_id):
    item = get_object_or_404(Item, id=item_id, user=request.user)
    
    if request.method == 'POST':
        total = int(request.POST.get('total_chapters', 0))
        item.total_chapters = total
        item.save()
        
        # Crear capítulos si no existen
        for i in range(1, total + 1):
            Chapter.objects.get_or_create(item=item, number=i)
        
        messages.success(request, f'{total} capítulos creados')
        return redirect('item_detail', item_id=item.id)
    
    context = {'item': item}
    return render(request, 'collection/manage_chapters.html', context)

@login_required
def toggle_chapter(request, chapter_id):
    chapter = get_object_or_404(Chapter, id=chapter_id, item__user=request.user)
    chapter.watched = not chapter.watched
    if chapter.watched:
        chapter.watched_date = timezone.now()
    else:
        chapter.watched_date = None
    chapter.save()
    return redirect('item_detail', item_id=chapter.item.id)

@login_required
def edit_chapter(request, chapter_id):
    chapter = get_object_or_404(Chapter, id=chapter_id, item__user=request.user)
    
    if request.method == 'POST':
        form = ChapterForm(request.POST, instance=chapter)
        if form.is_valid():
            form.save()
            messages.success(request, 'Capítulo actualizado')
            return redirect('item_detail', item_id=chapter.item.id)
    else:
        form = ChapterForm(instance=chapter)
    
    context = {'form': form, 'chapter': chapter}
    return render(request, 'collection/edit_chapter.html', context)

@login_required
def autocomplete_info(request, item_id):
    item = get_object_or_404(Item, id=item_id, user=request.user)
    
    result = autocomplete_item(item)
    
    if result['updated']:
        # Guardar sitios de streaming en sesión
        request.session[f'streaming_{item_id}'] = result['streaming']
        messages.success(request, f'¡Información autocompletada! Encontrados {len(result["streaming"])} sitios de streaming.')
    else:
        messages.warning(request, 'No se pudo encontrar información para este título.')
    
    return redirect('item_detail', item_id=item.id)

@login_required
def create_ticket(request):
    if request.method == 'POST':
        form = TicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.user = request.user
            ticket.save()
            ActivityLog.objects.create(user=request.user, username=request.user.username, action='create_ticket', details=f'Ticket: {ticket.subject}')
            messages.success(request, 'Ticket creado. Te responderemos pronto.')
            return redirect('my_tickets')
    else:
        form = TicketForm()
    
    return render(request, 'collection/create_ticket.html', {'form': form})

@login_required
def my_tickets(request):
    tickets = Ticket.objects.filter(user=request.user)
    subscription_tickets = SubscriptionTicket.objects.filter(user=request.user)
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    return render(request, 'collection/my_tickets.html', {
        'tickets': tickets,
        'subscription_tickets': subscription_tickets,
        'profile': profile
    })

@login_required
def admin_tickets(request):
    if not request.user.is_staff:
        messages.error(request, 'No tienes permiso')
        return redirect('home')
    
    tickets = Ticket.objects.all()
    status_filter = request.GET.get('status')
    if status_filter:
        tickets = tickets.filter(status=status_filter)
    
    return render(request, 'collection/admin_tickets.html', {'tickets': tickets})

@login_required
def respond_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    
    # Verificar permisos
    if not request.user.is_staff and ticket.user != request.user:
        messages.error(request, 'No tienes permiso')
        return redirect('home')
    
    if request.method == 'POST':
        message_text = request.POST.get('message')
        if message_text:
            TicketMessage.objects.create(ticket=ticket, user=request.user, message=message_text)
            messages.success(request, 'Mensaje enviado')
        
        # Solo admin puede cambiar estado
        if request.user.is_staff:
            new_status = request.POST.get('status')
            if new_status:
                ticket.status = new_status
                ticket.save()
        
        return redirect('respond_ticket', ticket_id=ticket.id)
    
    chat_messages = ticket.messages.all()
    return render(request, 'collection/respond_ticket.html', {'ticket': ticket, 'chat_messages': chat_messages})

@login_required
def activity_logs(request):
    if not request.user.is_staff:
        messages.error(request, 'No tienes permiso')
        return redirect('home')
    
    logs = ActivityLog.objects.all()
    username = request.GET.get('username')
    action = request.GET.get('action')
    
    if username:
        logs = logs.filter(username__icontains=username)
    if action:
        logs = logs.filter(action=action)
    
    context = {
        'logs': logs[:100],
        'action_choices': ActivityLog.ACTION_CHOICES,
    }
    return render(request, 'collection/activity_logs.html', context)

@login_required
def export_logs_pdf(request):
    if not request.user.is_staff:
        messages.error(request, 'No tienes permiso')
        return redirect('home')
    
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from django.http import HttpResponse
    from datetime import datetime
    import urllib.request
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="logs_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
    
    # Descargar logo
    logo_url = 'https://cdn-icons-png.flaticon.com/512/4470/4470256.png'
    logo_path = '/tmp/shrine_logo.png'
    try:
        urllib.request.urlretrieve(logo_url, logo_path)
    except:
        logo_path = None
    
    def add_logo(canvas, doc):
        if logo_path:
            canvas.drawImage(logo_path, 0.5*inch, A4[1] - 1*inch, width=0.6*inch, height=0.6*inch, preserveAspectRatio=True)
    
    doc = SimpleDocTemplate(response, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()
    
    # Título
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=24, textColor=colors.HexColor('#667eea'))
    elements.append(Paragraph('Logs de Actividad - The Shrine', title_style))
    elements.append(Spacer(1, 0.3*inch))
    
    # Filtros
    username = request.GET.get('username')
    action = request.GET.get('action')
    
    logs = ActivityLog.objects.all()
    if username:
        logs = logs.filter(username__icontains=username)
    if action:
        logs = logs.filter(action=action)
    
    # Tabla
    data = [['Fecha/Hora', 'Usuario', 'Acción', 'Detalles']]
    
    for log in logs[:200]:
        data.append([
            log.timestamp.strftime('%d/%m/%Y %H:%M'),
            log.username,
            log.get_action_display(),
            log.details[:50] + '...' if len(log.details) > 50 else log.details
        ])
    
    table = Table(data, colWidths=[1.5*inch, 1.2*inch, 1.5*inch, 3*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
    ]))
    
    elements.append(table)
    doc.build(elements, onFirstPage=add_logo, onLaterPages=add_logo)
    
    return response

@login_required
def backup_database(request):
    if not request.user.is_staff:
        messages.error(request, 'No tienes permiso')
        return redirect('home')
    
    from django.http import HttpResponse
    from datetime import datetime
    import shutil
    import os
    
    db_path = 'db.sqlite3'
    if os.path.exists(db_path):
        response = HttpResponse(content_type='application/x-sqlite3')
        response['Content-Disposition'] = f'attachment; filename="backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.sqlite3"'
        
        with open(db_path, 'rb') as f:
            response.write(f.read())
        
        return response
    else:
        messages.error(request, 'Base de datos no encontrada')
        return redirect('home')

@login_required
def restore_backup(request):
    if not request.user.is_staff:
        messages.error(request, 'No tienes permiso')
        return redirect('home')
    
    if request.method == 'POST' and request.FILES.get('backup_file'):
        import shutil
        import os
        
        backup_file = request.FILES['backup_file']
        db_path = 'db.sqlite3'
        temp_path = 'temp_backup.sqlite3'
        
        with open(temp_path, 'wb+') as destination:
            for chunk in backup_file.chunks():
                destination.write(chunk)
        
        shutil.copy2(temp_path, db_path)
        os.remove(temp_path)
        
        messages.success(request, 'Backup restaurado exitosamente')
        return redirect('backup_management')
    
    return redirect('backup_management')

@login_required
def backup_management(request):
    if not request.user.is_staff:
        messages.error(request, 'No tienes permiso')
        return redirect('home')
    
    return render(request, 'collection/backup_management.html')

@login_required
def create_subscription_ticket(request, plan):
    if plan not in ['basic', 'pro', 'unlimited']:
        messages.error(request, 'Plan inválido')
        return redirect('my_collection')
    
    # Verificar si ya tiene un ticket pendiente o en progreso
    existing = SubscriptionTicket.objects.filter(
        user=request.user,
        status__in=['pending', 'in_progress']
    ).exists()
    
    if existing:
        messages.warning(request, 'Ya tienes una solicitud de suscripción en proceso')
        return redirect('my_subscription_tickets')
    
    SubscriptionTicket.objects.create(user=request.user, plan=plan)
    messages.success(request, 'Solicitud de suscripción enviada. Un administrador se pondrá en contacto contigo.')
    return redirect('my_subscription_tickets')

@login_required
def my_subscription_tickets(request):
    tickets = SubscriptionTicket.objects.filter(user=request.user)
    return render(request, 'collection/my_subscription_tickets.html', {'tickets': tickets})

@login_required
def subscription_ticket_detail(request, ticket_id):
    ticket = get_object_or_404(SubscriptionTicket, id=ticket_id)
    
    if not request.user.is_staff and ticket.user != request.user:
        messages.error(request, 'No tienes permiso')
        return redirect('home')
    
    if request.method == 'POST':
        message_text = request.POST.get('message')
        if message_text:
            SubscriptionMessage.objects.create(ticket=ticket, user=request.user, message=message_text)
            if ticket.status == 'pending':
                ticket.status = 'in_progress'
                ticket.save()
            messages.success(request, 'Mensaje enviado')
        
        if request.user.is_staff:
            new_status = request.POST.get('status')
            if new_status == 'approved':
                profile, created = UserProfile.objects.get_or_create(user=ticket.user)
                profile.plan = ticket.plan
                profile.save()
                ticket.status = 'approved'
                ticket.save()
                messages.success(request, 'Suscripción aprobada')
            elif new_status == 'rejected':
                ticket.status = 'rejected'
                ticket.save()
                messages.success(request, 'Solicitud rechazada')
        
        return redirect('subscription_ticket_detail', ticket_id=ticket.id)
    
    chat_messages = ticket.messages.all()
    return render(request, 'collection/subscription_ticket_detail.html', {'ticket': ticket, 'chat_messages': chat_messages})

@login_required
def admin_subscription_tickets(request):
    if not request.user.is_staff:
        messages.error(request, 'No tienes permiso')
        return redirect('home')
    
    tickets = SubscriptionTicket.objects.all()
    status_filter = request.GET.get('status')
    if status_filter:
        tickets = tickets.filter(status=status_filter)
    
    return render(request, 'collection/admin_subscription_tickets.html', {'tickets': tickets})
