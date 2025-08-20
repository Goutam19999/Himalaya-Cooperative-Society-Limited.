from django.urls import re_path
from wagtail import hooks
from .models import ChoiceListingPage
from django.utils.html import format_html

@hooks.register('register_routes')
def custom_choice_routes():
    return [
        # Matches /choices/goodluck-himalayan/
        re_path(r'^choices/(?P<type>[\w-]+)-Himalayan Co-operative socity ltd./$', ChoiceListingPage.serve_choice_type),
    ]
