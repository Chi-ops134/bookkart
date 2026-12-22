"""Limits how often someone can try to log in, register or ask for a password reset.

Tries are counted in the database, so every server behind the load balancer
shares the same count.
"""
import hashlib
import math
from datetime import timedelta

from django.conf import settings
from django.shortcuts import render
from django.utils import timezone

from .models import Attempt

WINDOW = 60          # seconds
TRIES = 5            # per person (login) or per connection (register, reset)
LOGIN_TRIES_IP = 30  # wrong logins per connection, across all usernames

LOGIN = ('login', 'admin:login')
OTHERS = ('customerregistration', 'password_reset')


def client_ip(request):
    # When hosted on Render or Vercel, their own servers tell us the visitor's address
    for header in settings.CLIENT_IP_HEADERS:
        if request.META.get(header):
            return request.META[header].split(',')[0].strip()
    ip = request.META.get('REMOTE_ADDR', '')
    # The load balancer overwrites this header, so visitors can't fake it.
    # It is ignored when the site runs without the balancer.
    if settings.BEHIND_BALANCER:
        ip = request.META.get('HTTP_X_FORWARDED_FOR', ip).split(',')[-1].strip()
    return ip


def make_key(*parts):
    return hashlib.sha256('|'.join(parts).encode()).hexdigest()


def take(key, limit):
    """Record a try. Returns (attempt, seconds to wait); the wait is 0 when allowed."""
    now = timezone.now()
    since = now - timedelta(seconds=WINDOW)
    attempt = Attempt.objects.create(key=key, at=now)
    recent = list(Attempt.objects.filter(key=key, at__gt=since).order_by('-at', '-id').values_list('at', flat=True)[:limit + 1])
    if len(recent) <= limit:
        return attempt, 0
    attempt.delete()  # a blocked try doesn't make the wait longer
    oldest = recent[-1]
    return None, max(1, math.ceil((oldest - since).total_seconds()))


class RateLimitMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        # A correct password clears that person's wrong tries
        if response.status_code == 302 and getattr(request, 'login_key', None):
            Attempt.objects.filter(key=request.login_key).delete()
            request.ip_attempt.delete()
        return response

    def process_view(self, request, view, args, kwargs):
        name = request.resolver_match.view_name
        if request.method != 'POST' or name not in LOGIN + OTHERS:
            return None
        Attempt.objects.filter(at__lt=timezone.now() - timedelta(seconds=WINDOW * 5)).delete()
        ip = client_ip(request)
        if name in LOGIN:
            username = request.POST.get('username', '').strip().lower()
            key = make_key('login', ip, username)
            _, wait = take(key, TRIES)
            if not wait:
                request.ip_attempt, wait = take(make_key('login-ip', ip), LOGIN_TRIES_IP)
                request.login_key = None if wait else key
        else:
            _, wait = take(make_key(name, ip), TRIES)
        if wait:
            response = render(request, 'slow_down.html', {'wait': wait, 'back': request.get_full_path()}, status=429)
            response['Retry-After'] = str(wait)
            return response
        return None
