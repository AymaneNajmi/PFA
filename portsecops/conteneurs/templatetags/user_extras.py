from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def has_actor(context):
    user = context.get('request').user if context.get('request') else None
    if not user or not user.is_authenticated:
        return False
    try:
        return hasattr(user, 'actor') and user.actor is not None
    except Exception:
        return False
