from functools import wraps
from io import BytesIO
from uuid import uuid4

from django import forms
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth.views import LoginView
from django.core.files.base import ContentFile
from django.db import transaction
from django.http import Http404, HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST
from PIL import Image, ImageOps

from .models import Certification, ContactMessage, Education, Internship, Profile, Project, Skill

SECTIONS = {
    "profile": ("Profile", Profile, "designation bio location portrait email github linkedin"),
    "projects": ("Projects", Project, "title summary description tech_stack cover github_link live_link"),
    "experience": ("Experience", Internship, "company role duration description"),
    "education": ("Education", Education, "institute degree year"),
    "skills": ("Skills", Skill, "category name proficiency"),
    "certifications": ("Certifications", Certification, "title issuer year description credential_link image"),
    "resume": ("Résumé", Profile, "resume"),
    "messages": ("Messages", ContactMessage, ""),
}
ORDER = {"projects": ("position", "-created_date"), "certifications": ("-year","-pk"),
         "education": ("-year",), "messages": ("-timestamp",), "skills": ("category","pk")}


class OwnerForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not (user.is_staff and user.is_superuser):
            raise self.get_invalid_login_error()


class OwnerLogin(LoginView):
    template_name = "studio/login.html"
    authentication_form = OwnerForm


def private(view):
    @never_cache
    @login_required
    @wraps(view)
    def check(request, *args, **kwargs):
        if not (request.user.is_staff and request.user.is_superuser):
            return HttpResponseForbidden("Owner access required.")
        return view(request, *args, **kwargs)
    return check


def profile():
    return Profile.objects.filter(pk=1).first() or Profile(pk=1)


def context(section, **extra):
    return dict(active=section, sections=[(k,v[0]) for k,v in SECTIONS.items()],
                owner=profile(), unread=ContactMessage.objects.filter(opened=False).count(), **extra)


def records(section):
    if section not in SECTIONS or SECTIONS[section][1] is Profile:
        raise Http404
    return SECTIONS[section][1].objects.order_by(*ORDER.get(section, ("pk",)))


@private
def overview(request):
    stats = [(s, SECTIONS[s][0], records(s).count())
             for s in ("projects", "certifications", "experience", "messages")]
    return render(request, "studio/overview.html", context("overview", title="Overview",
                  stats=stats, projects=records("projects")[:4], inbox=records("messages")[:3],
                  drafts=sum(records(k).filter(published=False).count() for k in
                             ("projects","certifications","experience","education","skills"))))


@private
def listing(request, section):
    if section in ("profile","resume"):
        return edit(request, section)
    rows = records(section)
    return render(request, "studio/list.html", context(section, title=SECTIONS[section][0], rows=rows))


class ContentForm(forms.ModelForm):
    def clean(self):
        data = super().clean()
        for key in ("github","linkedin","github_link","live_link","credential_link"):
            if data.get(key) and not data[key].lower().startswith("https://"):
                self.add_error(key, "Use a secure https:// address.")
        for key in self.files:
            upload = data.get(key)
            if not upload or key not in self.fields:
                continue
            if upload.size > 5 * 1024 * 1024:
                self.add_error(key, "Maximum file size is 5 MB.")
                continue
            if key == "resume":
                if not upload.name.lower().endswith(".pdf") or upload.read(5) != b"%PDF-":
                    self.add_error(key, "Choose a PDF résumé.")
                upload.seek(0)
                upload.name = uuid4().hex + ".pdf"
            elif key in ("image","portrait","cover"):
                try:
                    photo = Image.open(upload)
                    if photo.width * photo.height > 24000000:
                        raise ValueError
                    photo = ImageOps.exif_transpose(photo).convert("RGB")
                    photo.thumbnail((2200,2200))
                    buf = BytesIO()
                    photo.save(buf, format="JPEG", quality=90)
                    data[key] = ContentFile(buf.getvalue(), name=uuid4().hex+".jpg")
                except (OSError, ValueError, Image.DecompressionBombError):
                    self.add_error(key, "Choose a valid image up to 24 megapixels.")
        return data


@private
def edit(request, section, pk=None):
    if section not in SECTIONS or section=="messages":
        raise Http404
    label, model, fields = SECTIONS[section]
    single = model is Profile
    obj = profile() if single else get_object_or_404(model, pk=pk) if pk else model()
    editor = forms.modelform_factory(model, form=ContentForm, fields=fields.split(),
        widgets={"bio":forms.Textarea(attrs={"rows":4}),"description":forms.Textarea(attrs={"rows":6})},
        labels={"tech_stack":"Tools and technologies","live_link":"Live URL","github_link":"GitHub URL",
                "resume":"Résumé PDF","designation":"Current role","credential_link":"Credential URL",
                "duration":"Dates","image":"Certificate image","degree":"Qualification"})
    form = editor(request.POST if request.method=="POST" else None, request.FILES if request.method=="POST" else None, instance=obj)
    if request.method=="POST" and form.is_valid():
        item=form.save(commit=False)
        if not single:
            item.published = request.POST.get("action")=="publish"
        if model is Skill and not item.user_id:
            item.user=request.user
        item.save()
        messages.success(request, "Changes saved." if single or item.published else "Draft saved. Open Preview to review it.")
        return redirect("studio_list", section=section)
    return render(request,"studio/edit.html",context(section,title=label if single else
        ("Edit " if pk else "Add ")+model._meta.verbose_name, form=form,single=single,obj=obj))


@private
def remove(request, section, pk):
    obj=get_object_or_404(records(section),pk=pk)
    if request.method=="POST":
        obj.delete()
        messages.success(request,"Deleted.")
        return redirect("studio_list",section=section)
    return render(request,"studio/delete.html",context(section,title="Confirm deletion", obj=obj))


@private
@require_POST
def reorder(request):
    ids=request.POST.getlist("order")
    with transaction.atomic():
        items={str(p.pk):p for p in Project.objects.select_for_update()}
        if len(ids)!=len(items) or set(ids)!=set(items):
            return JsonResponse({"error":"Reload projects before reordering."},status=400)
        for index,key in enumerate(ids,1):
            items[key].position=index
        Project.objects.bulk_update(list(items.values()),["position"])
    return JsonResponse({"saved": True})


@private
def settings(request):
    form=PasswordChangeForm(request.user, request.POST if request.method=="POST" else None)
    if request.method=="POST" and form.is_valid():
        update_session_auth_hash(request,form.save())
        messages.success(request,"Password updated.")
        return redirect("studio_settings")
    return render(request,"studio/edit.html",context("settings",title="Change password",form=form,single=True))


@private
@require_POST
def mark(request, pk):
    ContactMessage.objects.filter(pk=pk).update(opened=request.POST.get("opened")=="yes")
    return redirect("studio_list", section="messages")


class ContactForm(forms.ModelForm):
    class Meta:
        model=ContactMessage
        fields=("name","email","message")
        widgets={"message":forms.Textarea(attrs={"rows":4,"maxlength":3000})}

    def clean_message(self):
        value=self.cleaned_data["message"]
        if len(value)>3000:
            raise forms.ValidationError("Keep your message under 3,000 characters.")
        return value


@require_POST
def contact(request):
    form=ContactForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request,"Thanks, your message is in my inbox.", extra_tags='contact')
        return redirect("/#contact")
    from .public import home
    return home(request, contact_form=form)
