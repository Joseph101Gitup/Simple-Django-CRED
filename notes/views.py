from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import Http404
from .models import Note
from .forms import NoteForm, RegisterForm


# ─── Landing Page ────────────────────────────────────────────────────────────

def landing(request):
    """Public landing / marketing page."""
    if request.user.is_authenticated:
        return redirect('notes:list')
    return render(request, 'landing.html')


# ─── Authentication ───────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('notes:list')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}! 👋')
            return redirect(request.GET.get('next', 'notes:list'))
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'auth/login.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('notes:list')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f'Account created! Welcome, {user.username} 🎉')
        return redirect('notes:list')
    return render(request, 'auth/register.html', {'form': form})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'You have been logged out.')
    return redirect('landing')


# ─── Notes CRUD ───────────────────────────────────────────────────────────────

@login_required
def note_list(request):
    query = request.GET.get('q', '').strip()
    notes = Note.objects.filter(author=request.user)
    if query:
        notes = notes.filter(title__icontains=query) | notes.filter(content__icontains=query)
        notes = notes.distinct()
    return render(request, 'notes/list.html', {'notes': notes, 'query': query})


@login_required
def note_detail(request, pk):
    note = get_object_or_404(Note, pk=pk)
    if note.author != request.user:
        raise Http404
    return render(request, 'notes/detail.html', {'note': note})


@login_required
def note_create(request):
    form = NoteForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        note = form.save(commit=False)
        note.author = request.user
        note.save()
        messages.success(request, 'Note created successfully! ✅')
        return redirect('notes:detail', pk=note.pk)
    return render(request, 'notes/form.html', {'form': form, 'action': 'Create'})


@login_required
def note_update(request, pk):
    note = get_object_or_404(Note, pk=pk)
    if note.author != request.user:
        raise Http404
    form = NoteForm(request.POST or None, instance=note)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Note updated! ✏️')
        return redirect('notes:detail', pk=note.pk)
    return render(request, 'notes/form.html', {'form': form, 'action': 'Update', 'note': note})


@login_required
def note_delete(request, pk):
    note = get_object_or_404(Note, pk=pk)
    if note.author != request.user:
        raise Http404
    if request.method == 'POST':
        note.delete()
        messages.success(request, 'Note deleted.')
        return redirect('notes:list')
    return render(request, 'notes/confirm_delete.html', {'note': note})
