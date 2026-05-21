from django import template

register = template.Library()

STATUS_LABELS = {
    'CREATED':    ('Создана',               'secondary'),
    'CHECKING':   ('Проверка сырья',         'info'),
    'PURCHASING': ('Нужна закупка',          'warning'),
    'PRODUCING':  ('В производстве',         'primary'),
    'SELLING':    ('На продаже',             'success'),
    'DONE':       ('Выполнена',              'success'),
    'ERROR':      ('Ошибка',                 'danger'),
    # Loan statuses
    'ACTIVE':     ('Активен',                'warning'),
    'PAID':       ('Погашен',                'success'),
}

@register.filter
def get_attr(obj, attr):
    try:
        val = getattr(obj, attr)
        if callable(val):
            return val()
        # If this is a status field, return a badge
        if attr == 'status' and str(val) in STATUS_LABELS:
            label, color = STATUS_LABELS[str(val)]
            return label
        return val
    except Exception:
        return ""

@register.filter
def status_badge(val):
    """Returns a colored status label string (used in templates)."""
    if str(val) in STATUS_LABELS:
        label, color = STATUS_LABELS[str(val)]
        return f'<span class="badge bg-{color}">{label}</span>'
    return val

@register.simple_tag
def get_verbose_field_name(instance, field_name):
    try:
        return instance._meta.get_field(field_name).verbose_name.title()
    except Exception:
        if field_name == 'ingredients_summary':
            return "Состав"
        return field_name.replace("_", " ").title()
