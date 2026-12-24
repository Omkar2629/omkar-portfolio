from django.core.cache import cache
from django.http import HttpResponse
class Guard:
    def __init__(self,get_response): self.next=get_response
    def __call__(self,request):
        private=request.path.startswith(('/dashboard','/login','/logout'))
        if request.method=='POST' and request.path in ('/login/','/contact-submit/'):
            ip=request.headers.get('X-Real-IP') or request.META.get('REMOTE_ADDR','')
            key='post:'+request.path+ip
            cache.add(key,0,300)
            if cache.incr(key)>12:
                return HttpResponse('Please try again in five minutes.',status=429)
        response=self.next(request)
        if private:
            response['Cache-Control']='private, no-store'
            response['X-Robots-Tag']='noindex, nofollow'
        return response
