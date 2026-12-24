from django.urls import path,include,re_path
from django.http import Http404,FileResponse,HttpResponse
from django.conf import settings
from main import studio
from main.models import Project, Certification
def media(request,folder,name):
    rel=folder+'/'+name
    if folder in ('profile','resumes'):
        obj=studio.profile()
        valid=rel in (obj.portrait.name,obj.resume.name)
    elif folder=='projects': valid=Project.objects.filter(published=True,cover=rel).exists()
    else: valid=Certification.objects.filter(published=True,image=rel).exists()
    if not valid: raise Http404
    try: f=(settings.MEDIA_ROOT/rel).open('rb')
    except OSError: raise Http404
    return FileResponse(f,as_attachment=folder=='resumes',content_type='application/pdf' if folder=='resumes' else 'image/jpeg')
urlpatterns=[path('',include('main.urls')),path('robots.txt',lambda r:HttpResponse('User-agent: *\nDisallow: /dashboard/\nDisallow: /login/\n',content_type='text/plain')),re_path(r'^media/(?P<folder>projects|certifications|profile|resumes)/(?P<name>[\w.-]+\.(?:jpg|pdf))$',media)]
