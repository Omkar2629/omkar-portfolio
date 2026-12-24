from django.shortcuts import get_object_or_404, render
from . import studio
from .models import Project


def home(request, preview=False, contact_form=None):
    def rows(key):
        items=studio.records(key)
        return items if preview else items.filter(published=True)
    return render(request, "v2/home.html", {
        "projects":rows("projects"), "certifications":rows("certifications"),
        "internships":rows("experience"), "education":rows("education"), "skills":rows("skills"),
        "owner":studio.profile(), "preview":preview, "contact_form":contact_form or studio.ContactForm(),
    })


@studio.private
def preview(request):
    return home(request,preview=True)


def project(request, slug):
    item=get_object_or_404(Project,slug=slug,published=True)
    return render(request,"v2/detail.html",{"item":item})
