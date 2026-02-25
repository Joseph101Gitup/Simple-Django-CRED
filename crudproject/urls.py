from django.contrib import admin
from django.urls import path, include
from notes import views as note_views

urlpatterns = [
    path('admin/',    admin.site.urls),
    path('',          note_views.landing,      name='landing'),
    path('login/',    note_views.login_view,   name='login'),
    path('logout/',   note_views.logout_view,  name='logout'),
    path('register/', note_views.register_view, name='register'),
    path('notes/',    include('notes.urls', namespace='notes')),
]
