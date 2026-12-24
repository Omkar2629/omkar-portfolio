from django.urls import path
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static
from . import public, studio
from django.views.generic import RedirectView

urlpatterns = [
    path('', public.home, name="greet"),
    path('home/', public.home, name='home'),
    path('projects/', RedirectView.as_view(url="/#projects"), name='projects_list'),
    path('projects/<slug:slug>/', public.project, name='project_detail'),
    path('contact-submit/', studio.contact, name='contact_submit'),

    path('login/', studio.OwnerLogin.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    path('dashboard/', studio.overview, name='dashboard'),
    path('dashboard/preview/', public.preview, name='studio_preview'),
    path('dashboard/settings/', studio.settings, name='studio_settings'),
    path('dashboard/projects/order/', studio.reorder, name='studio_order'),
    path('dashboard/messages/<int:pk>/read/', studio.mark, name='studio_mark'),
    path('dashboard/<slug:section>/', studio.listing, name='studio_list'),
    path('dashboard/<slug:section>/add/', studio.edit, name='studio_add'),
    path('dashboard/<slug:section>/<int:pk>/', studio.edit, name='studio_edit'),
    path('dashboard/<slug:section>/delete/<int:pk>/', studio.remove, name='studio_delete'),
    path('edit-project/<int:pk>/', studio.edit, {'section':'projects'}),
    path('edit-skill/<int:pk>/', studio.edit, {'section':'skills'}),
]
