from django.contrib import admin
from .models import Note


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'priority', 'created_at', 'updated_at')
    list_filter = ('priority', 'author')
    search_fields = ('title', 'content')
