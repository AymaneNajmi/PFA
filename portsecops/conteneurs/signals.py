from django.db.models.signals import post_save, pre_delete, post_delete, pre_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import Conteneur, AuditLog, Actor
from portsecops.security_context import is_suspicious, get_reason, get_request_info


def _extract_actor(request=None):
    # If request present and authenticated, return user and actor objects
    if request is None:
        return None, None
    user = getattr(request, 'user', None)
    actor = None
    if user and user.is_authenticated:
        try:
            actor = user.actor
        except Exception:
            actor = None
    return user, actor


@receiver(post_save, sender=Conteneur)
def log_conteneur_save(sender, instance, created, **kwargs):
    # Expect views to pass 'request' in kwargs for attribution. Fallback to null.
    request = kwargs.get('request')
    user, actor = _extract_actor(request)
    action = 'CREATE' if created else 'UPDATE'
    info = get_request_info() if is_suspicious() else None
    AuditLog.objects.create(
        actor=user if user and hasattr(user, 'pk') else None,
        operator=actor if actor else None,
        action=action,
        model_name='Conteneur',
        object_pk=str(instance.pk),
        ip_address=info.get('ip') if info else None,
        description=f"{action} {instance.numero_conteneur}",
        extra={
            'numero_conteneur': instance.numero_conteneur,
            'nom_entreprise': instance.nom_entreprise,
            'suspicious': is_suspicious(),
            'reason': get_reason() if is_suspicious() else None,
        }
    )


@receiver(pre_delete, sender=Conteneur)
def log_conteneur_delete(sender, instance, **kwargs):
    request = kwargs.get('request')
    user, actor = _extract_actor(request)
    info = get_request_info() if is_suspicious() else None
    AuditLog.objects.create(
        actor=user if user and hasattr(user, 'pk') else None,
        operator=actor if actor else None,
        action='DELETE',
        model_name='Conteneur',
        object_pk=str(instance.pk),
        ip_address=info.get('ip') if info else None,
        description=f"DELETE {instance.numero_conteneur}",
        extra={
            'numero_conteneur': instance.numero_conteneur,
            'nom_entreprise': instance.nom_entreprise,
            'suspicious': is_suspicious(),
            'reason': get_reason() if is_suspicious() else None,
        }
    )


@receiver(post_save, sender=get_user_model())
def watch_user_post_save(sender, instance, created, **kwargs):
    """Detect password changes and rotate employer secret_code if request marked suspicious."""
    # To detect password change reliably, compare with previous password cached on pre_save
    old_pw = getattr(instance, '_old_password_cache', None)
    new_pw = getattr(instance, 'password', None)
    try:
        actor = instance.actor
    except Exception:
        actor = None
    pw_changed = (old_pw is not None and new_pw is not None and old_pw != new_pw)
    if pw_changed and actor and is_suspicious():
        # rotate secret for employer
        if actor.is_employer():
            actor.rotate_secret_code()
            AuditLog.objects.create(
                actor=instance,
                operator=actor,
                action='SUSPICIOUS',
                model_name='User',
                object_pk=str(instance.pk),
                description='Password changed during suspicious request; rotated secret_code',
                extra={'reason': get_reason(), 'request_info': get_request_info()},
            )




@receiver(pre_save, sender=get_user_model())
def cache_old_password(sender, instance, **kwargs):
    """Cache the existing password hash before save for comparison in post_save."""
    if instance.pk:
        User = get_user_model()
        try:
            prev = User.objects.filter(pk=instance.pk).values_list('password', flat=True).first()
            instance._old_password_cache = prev
        except Exception:
            instance._old_password_cache = None
