from django import template

register = template.Library()


@register.filter
def has_socio(user):
    """Verifica si el usuario tiene un Socio asociado."""
    return hasattr(user, 'socio')
