
from .models import Choice, CompanyInfo, ContactPage, EmployeeGroup, EmployeeGroupPage, MenuItem, NavMenuSettings, ProgramOffer,Message, ServiceTake
from home.models import ReportPage


def choice_types(request):
    return {
        'choice_types': Choice.CHOICE_TYPE
    }

def global_context(request):
    return {
        "report_page": ReportPage.objects.live().first()
    }


def employee_groups(request):
    return {
        'employee_groups': EmployeeGroup.objects.filter(parent__isnull=True).prefetch_related('subgroups')
    }

def employee_group_page_link(request):
    page = EmployeeGroupPage.objects.live().first()
    return {'employee_group_page': page}

def global_contact_page(request):
    contact_page = ContactPage.objects.live().first()
    return {'contact_page': contact_page}

# your_app/context_processors.py
import nepali_datetime

NEPALI_MONTHS = [
    "बैशाख", "जेठ", "असार", "श्रावण", "भदौ", "आश्विन",
    "कार्तिक", "मंसिर", "पौष", "माघ", "फाल्गुण", "चैत्र"
]

NEPALI_WEEKDAYS = [
    "सोमवार", "मंगलवार", "बुधवार", "बिहीवार", "शुक्रवार", "शनिवार", "आइतवार"
]

def eng_to_nepali_numerals(number):
    nepali_digits = "०१२३४५६७८९"
    return ''.join(nepali_digits[int(d)] if d.isdigit() else d for d in str(number))

def get_formatted_nepali_date():
    today = nepali_datetime.date.today()
    year = eng_to_nepali_numerals(today.year)
    month = NEPALI_MONTHS[today.month - 1]
    day = eng_to_nepali_numerals(today.day)
    weekday = NEPALI_WEEKDAYS[today.weekday()]
    return f"वि.सं. {year} {month} {day} {weekday}"

# 👇 This is the context processor
def nepali_date_context(request):
    return {
        'formatted_nepali_date': get_formatted_nepali_date()
    }
def company_info_context(request):
    try:
        company_info = CompanyInfo.objects.live().first()
    except CompanyInfo.DoesNotExist:
        company_info = None

    return {
        'company_info': company_info,
    }
def global_services(request):
    return {
        'service_takes': ServiceTake.objects.all()
    }
def global_messages(request):
    return {
        'welcome_message': Message.objects.filter(message_type="welcome").first(),
        'official_message': Message.objects.filter(message_type="official").first(),
    }

def program_offers_processor(request):
    return {
        'program_offers': ProgramOffer.objects.filter(parent__isnull=True)
    }
def global_menu_items(request):
    return {
        'menu_items': MenuItem.objects.filter(parent=None, is_active=True)
    }


def nav_menu_settings(request):
    nav_settings = NavMenuSettings.objects.first()
    context = {}

    if nav_settings:
        if nav_settings.nav_alignment and nav_settings.nav_alignment != 'none':
            context['nav_alignment'] = nav_settings.nav_alignment
        if nav_settings.header_color:
            context['header_color'] = nav_settings.header_color
        if nav_settings.footer_color:
            context['footer_color'] = nav_settings.footer_color

    return context
