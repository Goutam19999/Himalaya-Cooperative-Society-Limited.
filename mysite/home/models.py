
import datetime
from django import forms
from django.db import models
from django.shortcuts import redirect, render
from modelcluster.fields import ParentalKey
import requests
from wagtail.models import Orderable
from wagtail.models import Page
from wagtail.fields import RichTextField
from wagtail.admin.panels import FieldPanel, MultiFieldPanel, InlinePanel,PageChooserPanel
from wagtail.fields import StreamField
from wagtail import blocks
from modelcluster.models import ClusterableModel
from wagtail.snippets.models import register_snippet
from django.http import Http404
from home.utils.date_conversion import  get_bs_month_name
from wagtail.documents.models import Document

@register_snippet
class MenuItem(models.Model):
    title = models.CharField(max_length=255)
    link_page = models.ForeignKey(
        Page,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+'
    )
    external_url = models.CharField(
    max_length=500,
    blank=True,
    null=True,
    help_text="Can be a full URL (https://...) or a relative path (/news/)"
)
    parent = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name='children'
    )
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title

    def get_url(self):
        if self.link_page:
            return self.link_page.url
        elif self.external_url:
            return self.external_url
        return '#'
    @property
    def active_children(self):
       return self.children.filter(is_active=True).order_by('order')

    panels = [
        FieldPanel('title'),
        FieldPanel('link_page'),
        FieldPanel('external_url'),
        FieldPanel('parent'),
        FieldPanel('order'),
        FieldPanel('is_active'),
    ]

@register_snippet
class NavMenuSettings(models.Model):
    ALIGN_CHOICES = [
        ('left', 'Left'),
        ('center', 'Center'),
        ('right', 'Right'),
        ('none', 'None (default)'),
    ]

    nav_alignment = models.CharField(
        max_length=10,
        choices=ALIGN_CHOICES,
        default='none',
        help_text="Choose the alignment of the navigation menu."
    )

    header_color = models.CharField(
        max_length=7,
        blank=True,
        null=True,
        help_text="HEX color for the header background (e.g., #077502)"
    )

    footer_color = models.CharField(
        max_length=7,
        blank=True,
        null=True,
        help_text="HEX color for the footer background (e.g., #003366)"
    )

    panels = [
        FieldPanel('nav_alignment'),
        FieldPanel('header_color'),
        FieldPanel('footer_color'),
    ]

    def __str__(self):
        return "Navigation Menu Settings"

    class Meta:
        verbose_name = "Navigation Menu Setting"
        verbose_name_plural = "Navigation Menu Settings"
class HomePage(Page):

    body = RichTextField(blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("body", classname="full"),
    ]

    def get_context(self, request):
        context = super().get_context(request)
        context["company_info"] = CompanyInfo.objects.live().first()
        context["welcome_message"] = Message.objects.filter(
            message_type="welcome"
        ).first()
        context["official_message"] = Message.objects.filter(
            message_type="official"
        ).first()
        context["news_list"] = News.objects.all().order_by("-post_date")
        context["notifications"] = Notification.objects.all().order_by("-date")
        context["program"] = Program.objects.live().first()
        context['program_offers'] = ProgramOffer.objects.filter(parent__isnull=True)
        context["download_group"] = DownloadGroup.objects.first()
        context['service_takes'] = ServiceTake.objects.all()
        context['menu_items'] = MenuItem.objects.all()
        return context

@register_snippet
class Employee(ClusterableModel):
    name = models.CharField(max_length=100)
    position = models.CharField(max_length=100)
    address = models.CharField(max_length=250)
    active = models.BooleanField(default=True)
    ph_no = models.CharField(max_length=20,null=True,blank=True)
    groups = models.ManyToManyField(
        "EmployeeGroup", blank=True, related_name="employees"
    )
    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    panels = [
        FieldPanel("name"),
        FieldPanel("position"),
        FieldPanel("address"),
        FieldPanel("ph_no"),
        FieldPanel("groups"),
        FieldPanel("image"),
        InlinePanel("email_addresses", label="Email Addresses"),
        FieldPanel("active"),
    ]

    def __str__(self):
        return f"{self.name}"
class EmailAddress(models.Model):
    employee = ParentalKey("Employee", on_delete=models.CASCADE, related_name="email_addresses")
    email = models.EmailField()

    panels = [FieldPanel("email")]

    def __str__(self):
        return self.email
    
@register_snippet
class EmployeeGroup(models.Model):
    name = models.CharField(max_length=100)
    parent = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='subgroups'
    )

    panels = [
        FieldPanel("name"),
        FieldPanel("parent"),
    ]

    def __str__(self):
        return self.name

class EmployeeGroupPage(Page):
    template = "home/detail/employee_group_page.html"

    def get_context(self, request):
        context = super().get_context(request)
        group_id = request.GET.get("group_id")

        selected_group = None
        employees = []
        choice_type_label = None

        if group_id:
            selected_group = EmployeeGroup.objects.filter(id=group_id).first()
            if selected_group:
                employees = (
                    selected_group.employees
                    .filter(active=True)
                    .prefetch_related("email_addresses")
                )
                choice_type_label = selected_group.name

        context["selected_group"] = selected_group
        context["employees"] = employees
        context["choice_type_label"] = choice_type_label
        return context

class PhoneNumber(models.Model):
    company = ParentalKey('home.CompanyInfo', related_name='phone_numbers', on_delete=models.CASCADE)
    position = models.CharField(max_length=255)
    number = models.CharField(max_length=20)

    panels = [
        FieldPanel('position'),
        FieldPanel('number'),
    ]

    def __str__(self):
        return f"{self.position} – {self.number}"
class CompanyInfo(Page):
    company_name = models.CharField(max_length=255, default="Himalaya Cooperative")
    address = models.TextField(blank=True)
    full_address = models.TextField(blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    about = models.TextField(blank=True)
    massage = models.TextField(blank=True)
    open = models.TextField(blank=True)
    logo = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    info_officer_phone = models.CharField(
    max_length=20,
    blank=True,
    null=True,
    verbose_name="Phone Number (सूचना अधिकारी)"
    )
    services = StreamField(
        [
            ("service", blocks.CharBlock(label="Service Name")),
        ],
        blank=True,
        verbose_name="Services",
    )

    important_links = StreamField(
        [
            (
                "link",
                blocks.StructBlock(
                    [
                        ("title", blocks.CharBlock(required=True)),
                        ("url", blocks.URLBlock(required=True)),
                    ]
                ),
            ),
        ],
        blank=True,
        verbose_name="Important Links",
    )
    president_name = models.CharField(max_length=100, blank=True)
    president_position = models.CharField(max_length=100, blank=True)
    president_address = models.CharField(max_length=250, blank=True)
    president_ph_no = models.CharField(max_length=20, blank=True)
    president_email = models.EmailField(blank=True)
    president_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    content_panels = Page.content_panels + [
        FieldPanel("company_name"),
        FieldPanel("logo"),
        FieldPanel("address"),
        FieldPanel("full_address"),
        FieldPanel("email"),
        FieldPanel("website"),
        FieldPanel("about"),
        FieldPanel("massage"),
        FieldPanel("services"),
        FieldPanel("important_links"),
        InlinePanel("details", label="Company Details"),
        FieldPanel("open"),
        FieldPanel("info_officer_phone"),
        InlinePanel("phone_numbers", label="Phone Numbers"),
        InlinePanel("payment_methods", label="Payment Methods"),
        FieldPanel("president_name"),
        FieldPanel("president_position"),
        FieldPanel("president_address"),
        FieldPanel("president_ph_no"),
        FieldPanel("president_email"),
        FieldPanel("president_image"),
    ]

class ContactPage(Page):
    intro = RichTextField(blank=True)
    thank_you_text = RichTextField(blank=True)
    map_embed_url = models.URLField(
    blank=True,
    max_length=500,  # 🔧 increase limit from default 200
    help_text="Google Maps embed link"
)

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
        FieldPanel("thank_you_text"),
        FieldPanel("map_embed_url"),
    ]

    def serve(self, request):
        from django import forms

        class ContactForm(forms.Form):
            name = forms.CharField(max_length=100)
            email = forms.EmailField()
            subject = forms.CharField(max_length=150)
            message = forms.CharField(widget=forms.Textarea)

        form = ContactForm(request.POST or None)
        company_info = CompanyInfo.objects.first()
        show_thank_you = False  # 👈 Track if form was submitted successfully

        if request.method == 'POST' and form.is_valid():
            ContactMessage.objects.create(
                name=form.cleaned_data['name'],
                email=form.cleaned_data['email'],
                subject=form.cleaned_data['subject'],
                message=form.cleaned_data['message'],
            )
            show_thank_you = True  # 👈 Flag set to True

        return render(request, "home/contact.html", {
            "page": self,
            "form": form,
            "company_info": company_info,
            "show_thank_you": show_thank_you,  # 👈 Pass the flag
        })


@register_snippet
class ContactMessage(models.Model):
    name= models.CharField(max_length=255)
    email = models.EmailField()
    subject = models.CharField(max_length=255,blank=True,null=True)
    message  = models.TextField(blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    panels = [
        FieldPanel("name"),
        FieldPanel("email"),
        FieldPanel("subject"),
        FieldPanel("message"),
    ]

    def __str__(self):
        return f"Message from {self.name} - {self.subject}"     
@register_snippet
class Message(models.Model):
    MESSAGE_TYPES = [
        ("welcome", "Welcome Message"),
        ("official", "Official Message"),
    ]

    message_type = models.CharField(max_length=20, choices=MESSAGE_TYPES)
    title = models.CharField(max_length=255)
    message = RichTextField()
    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    name = models.CharField(max_length=255, blank=True)
    post = models.CharField(max_length=255, blank=True)
    panels = [
        FieldPanel("message_type"),
        FieldPanel("title"),
        FieldPanel("message"),
        FieldPanel("image"),
        MultiFieldPanel(
            [
                FieldPanel("name"),
                FieldPanel("post"),
            ],
            heading="Official Message Info",
            help_text="Fill these only if message type is 'Official Message'",
        ),
    ]
    def __str__(self):
        return f"{self.title} ({self.get_message_type_display()})"

    class Meta:
        verbose_name = "Message"
        verbose_name_plural = "Messages"

class CompanyDetail(Orderable):
    parent = ParentalKey(
        "CompanyInfo", related_name="details", on_delete=models.CASCADE
    )
    icon = models.CharField(
        max_length=100, help_text="e.g. 'phone_enabled' (Material Icon name)"
    )
    title = models.CharField(max_length=100)
    value = models.CharField(max_length=255)

    panels = [
        FieldPanel("icon"),
        FieldPanel("title"),
        FieldPanel("value"),
    ]

    def __str__(self):
        return f"{self.title}: {self.value}"

class PaymentMethodImage(Orderable):
    parent = ParentalKey(
        "CompanyInfo", related_name="payment_methods", on_delete=models.CASCADE
    )
    image = models.ForeignKey(
        "wagtailimages.Image", on_delete=models.CASCADE, related_name="+"
    )
    panels = [
        FieldPanel("image"),
    ]
    def __str__(self):
        return f"Payment Image for {self.parent.company_name}"

@register_snippet
class News(ClusterableModel):
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True,null=True, blank=True)  # Add slug field for URL uniqueness
    post_date = models.DateField()
    body = RichTextField(blank=True, default="")

    panels = [
        FieldPanel("title"),
        FieldPanel("slug"),
        FieldPanel("post_date"),
        FieldPanel("body"),
        InlinePanel("images", label="News Images"),
    ]
    def get_absolute_url(self):
       return f"/news/{self.slug}/"


    def __str__(self):
        return f"{self.title} ({self.post_date})"

    @property
    def main_image(self):
        return self.images.first().image if self.images.exists() else None


    @property
    def main_image(self):
        return self.images.first().image if self.images.exists() else None


class NewsImage(models.Model):
    news = ParentalKey("News", related_name="images", on_delete=models.CASCADE)
    image = models.ForeignKey(
        "wagtailimages.Image", on_delete=models.CASCADE, related_name="+"
    )

    panels = [
        FieldPanel("image"),
    ]

    def __str__(self):
        return f"Image for {self.news.title}"
@register_snippet
class NewsComment(models.Model):
    news = models.ForeignKey(News, on_delete=models.CASCADE, related_name='comments')
    name = models.CharField(max_length=255)
    email = models.EmailField()
    comment = models.TextField()
    website=models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    panels = [
        FieldPanel("news"),
        FieldPanel("name"),
        FieldPanel("email"),
        FieldPanel("website"),
        FieldPanel("comment"),
    ]

    def __str__(self):
        return f"Comment by {self.name} on {self.news.title}"
    
@register_snippet
class Notification(models.Model):
    title = models.CharField(max_length=255)
    date = models.DateField()

    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Main Image",
    )

    detail_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Detail Image",
    )

    panels = [
        FieldPanel("title"),
        FieldPanel("date"),
        FieldPanel("image"),
        FieldPanel("detail_image"),
    ]
    def get_absolute_url(self):
        return f"/notifications/{self.pk}/"


    def __str__(self):
        return f"Notification on {self.date}"

    class Meta:
        ordering = ["-date"]
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"

@register_snippet
class NotificationComment(models.Model):
    notifications = models.ForeignKey(Notification, on_delete=models.CASCADE, related_name='comments')
    name = models.CharField(max_length=255)
    email = models.EmailField()
    comment = models.TextField()
    website=models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    panels = [
        FieldPanel("notifications"),
        FieldPanel("name"),
        FieldPanel("email"),
        FieldPanel("website"),
        FieldPanel("comment"),
    ]

    def __str__(self):
        return f"Comment by {self.name} on {self.notifications.title}"    

class NotificationPage(Page):
    intro = models.CharField(max_length=255, blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
    ]

    def get_context(self, request):
        context = super().get_context(request)
        context["notifications"] = Notification.objects.prefetch_related("comments").all()
        context["intro"] = self.intro
        return context

    def get_template(self, request, *args, **kwargs):
        return "home/operation/notification.html"        

class Program(Page):
    # you can add other fields if needed

    content_panels = Page.content_panels + [
        InlinePanel("services", label="Services"),
        InlinePanel("extensions", label="Extensions"),
    ]
    def get_template(self, request, *args, **kwargs):
        return "home/operation/program.html"

class ProgramService(Orderable):
    parent = ParentalKey("Program", related_name="services", on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    icon = models.CharField(
        max_length=100, help_text="e.g. 'phone_enabled' (Material Icon name)"
    )
    panels = [
        FieldPanel("name"),
        FieldPanel("icon"),
    ]

    def __str__(self):
        return self.name

class ProgramExtension(Orderable):
    parent = ParentalKey("Program", related_name="extensions", on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    icon = models.CharField(
        max_length=100, help_text="e.g. 'phone_enabled' (Material Icon name)"
    )

    # 🔽 New: Link to a Wagtail page
    page = models.ForeignKey(
        Page,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+'
    )

    panels = [
        FieldPanel("name"),
        FieldPanel("icon"),
        PageChooserPanel("page"),  # 🔽 Added here
    ]

    def __str__(self):
        return self.name

@register_snippet
class Choice(models.Model):
    CHOICE_TYPE = [
        ("tribute", "श्रद्धाञ्जली"),
        ("goodluck", "शुभकामना"),
    ]
    type = models.CharField(max_length=20, choices=CHOICE_TYPE)
    title = models.CharField(max_length=255)
    date = models.DateField()
    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    panels = [
        FieldPanel("type"),
        FieldPanel("title"),
        FieldPanel("date"),
        FieldPanel("image"),
    ]
    def get_absolute_url(self):
       return f"/choices/{self.pk}/"

    def __str__(self):
        return f"{self.get_type_display()}: {self.title}"
from wagtail.contrib.routable_page.models import RoutablePageMixin, route
from django.shortcuts import get_object_or_404

class ChoiceListingPage(RoutablePageMixin, Page):
    template = "home/detail/choice_listing_page.html"

    def get_context(self, request):
        context = super().get_context(request)
        choice_type = request.GET.get('type')

        if choice_type:
            choices = Choice.objects.filter(type=choice_type).order_by('-date')
        else:
            choices = Choice.objects.all().order_by('-date')

        context['choices'] = choices
        context['choice_type'] = choice_type
        context['choice_type_label'] = dict(Choice.CHOICE_TYPE).get(choice_type, 'All')
        context['newly_published'] = Choice.objects.order_by('-date')[:5]

        return context

    @route(r'^detail/(?P<pk>\d+)/$')
    def choice_detail(self, request, pk):
        from .forms import ChoiceCommentForm
        choice = get_object_or_404(Choice, pk=pk)
        comments = choice.comments.all().order_by('-created_at')

        if request.method == 'POST':
            form = ChoiceCommentForm(request.POST)
            if form.is_valid():
                comment = form.save(commit=False)
                comment.choice = choice
                comment.save()
                return redirect(request.path)
        else:
            form = ChoiceCommentForm()

        return render(request, "home/detail/choice_detail_page.html", {
            "choice": choice,
            "page": self,
            "form": form,
            "comments": comments,
            "newly_published": Choice.objects.order_by('-date')[:5],
        })

    @classmethod
    def serve_choice_type(cls, request, type=None):
        page = cls.objects.live().first()
        if not page:
            raise Http404("Choice listing page not found")

        # Remove '-himalayan' from type if present
        clean_type = type.replace("-himalayan", "") if type else None
        return page.serve(request, type=clean_type)
@register_snippet
class ChoiceComment(models.Model):
    choice = models.ForeignKey("Choice", on_delete=models.CASCADE, related_name="comments")
    name = models.CharField(max_length=255)
    email = models.EmailField()
    website = models.CharField(max_length=255, blank=True)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    panels = [
        FieldPanel("choice"),
        FieldPanel("name"),
        FieldPanel("email"),
        FieldPanel("website"),
        FieldPanel("comment"),
    ]

    def __str__(self):
        return f"Comment by {self.name} on {self.choice.title}"    
    
@register_snippet
class AnnualReport(models.Model):
    title = models.CharField(max_length=255, verbose_name="शीर्षक")
    pdf_file = models.ForeignKey(
        'wagtaildocs.Document',
        null=True,
        blank=False,
        on_delete=models.SET_NULL,
        related_name='+',
        verbose_name="PDF फाइल"
    )

    panels = [
        FieldPanel('title'),
        FieldPanel('pdf_file'),
    ]

    def __str__(self):
        return self.title    

class ReportPage(Page):
    template = "home/detail/report_page.html"

    def get_context(self, request):
        context = super().get_context(request)
        context['reports'] = AnnualReport.objects.all().order_by('-id')
        return context
    
from wagtail.images.models import Image
@register_snippet
class ProgramOffer(models.Model):
    title = models.CharField(max_length=255)
    image = models.ForeignKey(
        Image,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+'
    )
    description = RichTextField(blank=True)
    parent = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name='children',
        help_text="Select parent program if this is a subprogram."
    )

    panels = [
        FieldPanel("title"),
        FieldPanel("image"),
        FieldPanel("description"),
        FieldPanel("parent"),
    ]

    def __str__(self):
        return self.title

class EMICalculatorPage(Page):
    intro = models.CharField(max_length=255, blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
    ]
    def get_template(self, request, *args, **kwargs):
        return "home/emi_calculator_page.html"
    def get_context(self, request):
        context = super().get_context(request)
        context['year_range'] = range(0, 31)     # 0 to 30 years
        context['month_range'] = range(0, 12 + 1)  # 0 to 12 months
        return context
from datetime import date
import requests
# Optional: currency display names (if needed)
CURRENCY_NAMES = {
    "USD": "U.S. Dollar",
    "EUR": "European Euro",
    "GBP": "UK Pound Sterling",
    "AUD": "Australian Dollar",
    "CAD": "Canadian Dollar",
    "CHF": "Swiss Franc",
    "CNY": "Chinese Yuan",
    "JPY": "Japanese Yen",
    "SAR": "Saudi Arabian Riyal",
    "SGD": "Singapore Dollar",
    "QAR": "Qatari Riyal",
    "THB": "Thai Baht",
    "AED": "UAE Dirham"
}
# Mapping from currency ISO3 to country ISO2 (for flag image)
CURRENCY_TO_COUNTRY = {
    "USD": "us", "EUR": "eu", "GBP": "gb", "AUD": "au", "CAD": "ca",
    "CHF": "ch", "CNY": "cn", "JPY": "jp", "SAR": "sa", "SGD": "sg",
    "QAR": "qa", "THB": "th", "AED": "ae", "INR": "in", "MYR": "my",
    "KRW": "kr", "SEK": "se", "DKK": "dk", "HKD": "hk", "KWD": "kw",
    "BHD": "bh", "OMR": "om"
}
class ExchangeRatePage(Page):
    subtitle = models.CharField(max_length=255, blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("subtitle"),
    ]
    def get_context(self, request):
        context = super().get_context(request)
        today = date.today().strftime("%Y-%m-%d")
        try:
            resp = requests.get(
                "https://www.nrb.org.np/api/forex/v1/rates",
                params={"from": today, "to": today, "page": 1, "per_page": 1},
                timeout=10
            )
            resp.raise_for_status()
            data = resp.json()
            payload = data.get("data", {}).get("payload", [])

            if payload:
                day_data = payload[0]
                rates_date = day_data.get("date")
                rates_raw = day_data.get("rates", [])
                forex_rates = []

                for rate in rates_raw:
                    currency = rate.get("currency", {})
                    iso3 = currency.get("iso3")
                    if not iso3:
                        continue
                    # Get country code and generate flag image URL
                    country_code = CURRENCY_TO_COUNTRY.get(iso3, "").lower()
                    flag_url = f"https://flagcdn.com/48x36/{country_code}.png" if country_code else ""
                    forex_rates.append({
                        "currency": iso3,
                        "currency_name": currency.get("name", "Unknown Currency"),
                        "unit": currency.get("unit"),
                        "buy": rate.get("buy"),
                        "sell": rate.get("sell"),
                        "flag_url": flag_url
                    })
            else:
                rates_date = None
                forex_rates = []
        except Exception as e:
            print("NRB API error:", e)
            rates_date = None
            forex_rates = []
        context["rates_date"] = rates_date
        context["forex_rates"] = forex_rates
        return context

import nepali_datetime
class BS2ADForm(forms.Form):
    today_bs = nepali_datetime.date.today()
    year = forms.ChoiceField(choices=[(y, y) for y in range(2000, 2090)], label="Year")
    month = forms.ChoiceField(choices=[(m, get_bs_month_name(nepali_datetime.date(2070, m, 1))) for m in range(1, 13)], label="Month")
    day = forms.ChoiceField(choices=[(d, d) for d in range(1, 32)], label="Day")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['year'].initial = self.today_bs.year
        self.fields['month'].initial = self.today_bs.month
        self.fields['day'].initial = self.today_bs.day


class AD2BSForm(forms.Form):
    today_ad = datetime.date.today()
    year = forms.ChoiceField(choices=[(y, y) for y in range(1950, 2100)], label="Year")
    month = forms.ChoiceField(choices=[(m, datetime.date(2000, m, 1).strftime("%B")) for m in range(1, 13)], label="Month")
    day = forms.ChoiceField(choices=[(d, d) for d in range(1, 32)], label="Day")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['year'].initial = self.today_ad.year
        self.fields['month'].initial = self.today_ad.month
        self.fields['day'].initial = self.today_ad.day


class NepaliDatePage(Page):
    subtitle = models.CharField(max_length=255, blank=True)

    content_panels = Page.content_panels + [
        FieldPanel('subtitle'),
    ]

    def serve(self, request):
        bs2ad_result = None
        ad2bs_result = None

        bs_form = BS2ADForm()
        ad_form = AD2BSForm()

        if request.method == 'POST':
            if 'bs2ad_submit' in request.POST:
                bs_form = BS2ADForm(request.POST)
                if bs_form.is_valid():
                    y = int(bs_form.cleaned_data['year'])
                    m = int(bs_form.cleaned_data['month'])
                    d = int(bs_form.cleaned_data['day'])
                    try:
                        bs_date = nepali_datetime.date(y, m, d)
                        ad_date = bs_date.to_datetime_date()
                        bs2ad_result = {
                            "year": ad_date.year,
                            "month": ad_date.strftime("%B"),
                            "day": ad_date.day,
                        }
                    except Exception:
                        bs2ad_result = "Invalid BS date"

            elif 'ad2bs_submit' in request.POST:
                ad_form = AD2BSForm(request.POST)
                if ad_form.is_valid():
                    y = int(ad_form.cleaned_data['year'])
                    m = int(ad_form.cleaned_data['month'])
                    d = int(ad_form.cleaned_data['day'])
                    try:
                        ad_date = datetime.date(y, m, d)
                        bs_date = nepali_datetime.date.from_datetime_date(ad_date)
                        ad2bs_result = {
                            "year": bs_date.year,
                            "month": get_bs_month_name(bs_date),
                            "day": bs_date.day,
                        }
                    except Exception:
                        ad2bs_result = "Invalid AD date"

        context = self.get_context(request)
        context.update({
            'bs_form': bs_form,
            'ad_form': ad_form,
            'bs2ad_result': bs2ad_result,
            'ad2bs_result': ad2bs_result,
        })
        return render(request, 'home/nepali_date_page.html', context)
    
@register_snippet
class DownloadGroup(ClusterableModel):
    """A group of downloadable files (e.g., 'Annual Reports')"""
    name = models.CharField(max_length=255)

    panels = [
        FieldPanel("name"),
        InlinePanel("files", label="Files"),
    ]

    def __str__(self):
        return self.name


class DownloadItem(models.Model):
    """Child file belonging to a DownloadGroup"""
    group = ParentalKey(DownloadGroup, related_name="files", on_delete=models.CASCADE)
    title = models.CharField(max_length=255 , blank=True)
    file = models.ForeignKey(
        'wagtaildocs.Document',
        on_delete=models.CASCADE,
        related_name="+",
        blank=True
    )

    panels = [
        FieldPanel("title"),
        FieldPanel("file"),
    ]

    def __str__(self):
        return self.title
class DownloadGroupPage(Page):
    intro = models.CharField(max_length=255, blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
    ]

    def get_template(self, request, *args, **kwargs):
        return "home/download_group.html"  # your custom template

    def get_context(self, request):
        context = super().get_context(request)
        # Get the first DownloadGroup snippet to pass to template
        context["download_groups"] = DownloadGroup.objects.all()
        context["intro"] = self.intro
        return context    
    
@register_snippet
class ServiceTake(ClusterableModel):
    title = models.CharField(max_length=255)
    google_font_icon = models.CharField(
        max_length=100,
        help_text="Enter Google Fonts icon class, e.g. 'fas fa-home'"
    )
  
    panels = [
        FieldPanel('title'),
        FieldPanel('google_font_icon'),
        InlinePanel('children', label="Child Items")
    ]

    def __str__(self):
        return self.title

class ServiceTakeChild(models.Model):
    service_take = ParentalKey(
        ServiceTake,
        on_delete=models.CASCADE,
        related_name='children'
    )
    title = models.CharField(max_length=255)
    pdf_file = models.ForeignKey(
        Document,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+'
    )

    panels = [
        FieldPanel('title'),
        FieldPanel('pdf_file'),
    ]

    def __str__(self):
        return self.title    
from wagtail.search import index    
class ArticlePage(Page):
    body = RichTextField(blank=True)
    search_fields = Page.search_fields + [
        index.SearchField('body'),
    ]
