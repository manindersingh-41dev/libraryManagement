from django import template

register = template.Library()

@register.filter
def availability_percent(available, total):
    try:
        val = int((available/total)*100)
        return val
    except ZeroDivisionError:
        return 0