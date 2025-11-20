from django import template
from django.utils.safestring import mark_safe
from django.utils.numberformat import format as number_format

register = template.Library()

@register.filter
def es_administrador(user):
    """
    Verifica si el usuario es administrador
    """
    return hasattr(user, 'colaborador') and user.colaborador.rol == 'Administrador'

@register.filter
def moneda(value):
    """
    Formatea un número como moneda (CLP)
    """
    try:
        value = float(value)
        formatted = number_format(
            value,
            decimal_pos=0,
            use_l10n=True,
            force_grouping=True
        )
        return f'${formatted}'
    except (ValueError, TypeError):
        return value

@register.filter
def has_any_role(user, roles_csv):
    if not hasattr(user, 'colaborador'):
        return False
    allowed = [r.strip() for r in roles_csv.split(',')]
    return user.colaborador.rol in allowed

@register.simple_tag
def get_verbose_name(instance, field_name):
    """
    Retorna el verbose_name de un campo del modelo
    """
    return instance._meta.get_field(field_name).verbose_name

@register.simple_tag
def get_value_display(instance, field_name):
    """
    Retorna el valor formateado de un campo del modelo
    """
    value = getattr(instance, field_name)
    if hasattr(instance, f'get_{field_name}_display'):
        return getattr(instance, f'get_{field_name}_display')()
    return value