from django.conf import settings

def turnstile_site_key(request):
    return {
        'TURNSTILE_SITE_KEY': settings.TURNSTILE_SITE_KEY,
    }


def contact_email(request):
    return {
        'CONTACT_EMAIL': settings.CONTACT_EMAIL,
    }
