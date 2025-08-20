
import json
from django.shortcuts import redirect, render, get_object_or_404
from .models import  Choice, Employee, ExchangeRatePage, Message, CompanyInfo, News, NewsComment, Notification, NotificationComment, ProgramOffer, ServiceTake  
from django.views.generic import TemplateView
from django.core.paginator import Paginator
from django.views.generic.detail import DetailView
from wagtail.models import Page
from django.db.models import Q

def message_detail_view(request, pk):
    message = get_object_or_404(Message, pk=pk)
    company_info = CompanyInfo.objects.first()
    welcome_message = Message.objects.filter(message_type='welcome').first()
    official_message = Message.objects.filter(message_type='official').first()
    return render(request, 'home/detail/message_detail.html', {
        'message': message,
        'company_info': company_info,
        'welcome_message': welcome_message,
        'official_message': official_message,
    })

def team_view(request):
    all_employees = Employee.objects.all()
    president = all_employees.filter(position="सञ्चालक अध्यक्ष").first()
    directors = Employee.objects.filter(groups__name='Directors').exclude(position="सञ्चालक अध्यक्ष")

    context = {
        'president': president,
        'directors': directors,
    }
    return render(request, 'home/detail/team_page.html', context)

class NotificationView(TemplateView):
    template_name = "home/operation/notification.html"
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        all_notifications = Notification.objects.all()
        paginator = Paginator(all_notifications, 10)
        page_number = self.request.GET.get("page")
        page_obj = paginator.get_page(page_number)
        context['page_obj'] = page_obj
        context['notifications'] = page_obj.object_list
        return context
    
class NewsView(TemplateView):
    template_name = "home/operation/news_activity.html"
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        all_news = News.objects.all()
        paginator = Paginator(all_news, 10) 
        page_number = self.request.GET.get("page")
        page_obj = paginator.get_page(page_number)
        context['page_obj'] = page_obj
        context['news'] = page_obj.object_list
        return context
        
def emp_list(request):     
    account = Employee.objects.filter(groups__name='accounting')
    education=Employee.objects.filter(groups__name='education')
    advisor=Employee.objects.filter(groups__name='advisor')
    emp_group=Employee.objects.filter(groups__name='emp group')
    saving=Employee.objects.filter(groups__name='saving')
    loan=Employee.objects.filter(groups__name='loan')
    context = {        
        'account': account,
        'education': education,
        'advisor': advisor,
        'emp_group': emp_group,
        'saving': saving,
        'loan': loan,
    }
    return render(request, 'home/detail/emp_list.html', context)
def news_detail(request, slug):
    news_item = get_object_or_404(News, slug=slug)
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        comment_text = request.POST.get("comment")

        if name and email and comment_text:
            NewsComment.objects.create(
                news=news_item,
                name=name,
                email=email,
                comment=comment_text
            )
            return redirect(request.path) 

    other_news = News.objects.exclude(id=news_item.id).order_by('-post_date')

    comments = news_item.comments.order_by('-created_at')

    context = {
        "news": news_item,
        "newly_published": other_news,
        "comments": comments,
    }
    return render(request, "home/detail/newspage.html", context)

def notification_detail(request, pk):
    notification_item = get_object_or_404(Notification, pk=pk)
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        comment_text = request.POST.get("comment")

        if name and email and comment_text:
            NotificationComment.objects.create(
                notification=notification_item,
                name=name,
                email=email,
                comment=comment_text
            )
            return redirect(request.path) 
    other_notifications = Notification.objects.exclude(id=notification_item.id).order_by('-date')
    comments = notification_item.comments.order_by('-created_at')
    context = {
        "notification": notification_item,
        "newly_published": other_notifications,
        "comments": comments,
    }
    return render(request, "home/detail/newspage.html", context)

class ProgramOfferDetailView(DetailView):
    model = ProgramOffer
    template_name = "home/detail/program_offer_detail.html"
    context_object_name = "program"

    def get_object(self, queryset=None):
        return get_object_or_404(ProgramOffer, pk=self.kwargs["pk"])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        program = self.get_object()
        children = program.children.all()
        child_id = self.request.GET.get("child_id")
        selected_child = None
        if child_id:
            try:
                selected_child = children.get(id=int(child_id))
            except (ProgramOffer.DoesNotExist, ValueError):
                selected_child = children.first()
        else:
            selected_child = children.first()
        subchildren = selected_child.children.all() if selected_child else []
        subchild_id = self.request.GET.get("subchild_id")
        selected_subchild = None
        if subchild_id and subchildren:
            try:
                selected_subchild = subchildren.get(id=int(subchild_id))
            except (ProgramOffer.DoesNotExist, ValueError):
                selected_subchild = subchildren.first()
        else:
            selected_subchild = subchildren.first() if subchildren else None
        context.update({
            "children": children,
            "selected_child": selected_child,
            "subchildren": subchildren,
            "selected_subchild": selected_subchild,
        })
        return context
    
    
def service_take_detail(request, pk):
    service = get_object_or_404(ServiceTake, pk=pk)
    return render(request, 'home/service_details.html', {
        'service': service,
    }) 
from django.shortcuts import render
from django.db.models import Q
import unicodedata
from .models import News, Notification, Choice

def custom_search_view(request):
    query = request.GET.get("query", "").strip()
    query = unicodedata.normalize("NFC", query)
    news_results = []
    notification_results = []
    choice_results = []
    if query:
        news_results = News.objects.filter(Q(title__icontains=query) | Q(body__icontains=query))
        notification_results = Notification.objects.filter(Q(title__icontains=query))
        choice_results = Choice.objects.filter(Q(title__icontains=query))
    context = {
        "query": query,
        "news_results": news_results,
        "notification_results": notification_results,
        "choice_results": choice_results,
    }
    return render(request, "home/custom_search_results.html", context)

from datetime import date, timedelta
import requests
def currency_detail(request, currency_code):
    range_map = {
        "1M": 30, "3M": 90, "6M": 180, "1Y": 365, "All": 1095
    }
    selected_range = request.GET.get("range", "1M")
    days = range_map.get(selected_range, 30)
    to_date = date.today()
    from_date = to_date - timedelta(days=days)
    exchange_page = ExchangeRatePage.objects.live().first()
    try:
        resp = requests.get(
            "https://www.nrb.org.np/api/forex/v1/rates",
            params={
                "from": from_date.strftime("%Y-%m-%d"),
                "to": to_date.strftime("%Y-%m-%d"),
                "per_page": 500
            },
            timeout=10
        )
        resp.raise_for_status()
        data = resp.json()
        payload = data.get("data", {}).get("payload", [])
        if payload is None:
            payload = []
    except Exception as e:
        print("Detail API error:", e)
        payload = []
    history = []
    for day in payload:
        if not isinstance(day, dict):
            continue
        rates = day.get("rates")
        if not rates:
            continue
        for rate in rates:
            if rate.get("currency", {}).get("iso3") == currency_code:
                try:
                    history.append({
                        "date": day.get("date"),
                        "buy": float(rate.get("buy", 0)),
                        "sell": float(rate.get("sell", 0)),
                    })
                except (TypeError, ValueError):
                    continue
    context = {
        "currency_code": currency_code,
        "history": json.dumps(sorted(history, key=lambda x: x["date"])),
        "selected_range": selected_range,
        "filter_labels": ["1M", "3M", "6M", "1Y", "All"],
        "exchange_page": exchange_page,
    }
    return render(request, "home/currency_detail.html", context)