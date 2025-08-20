# home/templatetags/navigation_tags.py

from django import template
from home.models import MenuItem, EmployeeGroup, EmployeeGroupPage

register = template.Library()

@register.inclusion_tag('partials/main_menu.html', takes_context=True)
def render_main_menu(context):
    try:
        # Get the first published EmployeeGroupPage
        employee_group_page = EmployeeGroupPage.objects.live().first()
    except EmployeeGroupPage.DoesNotExist:
        employee_group_page = None

    return {
        'menu_items': MenuItem.objects.filter(parent__isnull=True, is_active=True).prefetch_related('children'),
        'employee_groups': EmployeeGroup.objects.filter(parent__isnull=True).prefetch_related('subgroups'),
        'employee_group_page': employee_group_page,
        'welcome_message': context.get('welcome_message'),
        'official_message': context.get('official_message'),
        'request': context['request'],
    }
