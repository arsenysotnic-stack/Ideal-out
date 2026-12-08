from django.contrib.auth.decorators import permission_required, login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render
from .models import Company, Deal, Document, Product, Shipment, Location, Route, Terminal, Tank, Vessel, Operation, Country, Employee, Incoterm

@login_required
def home(request):
    permissions = request.user
    counts = {
        'shipments': Shipment.objects.count() if permissions.has_perm('registry.view_shipment') else None,
        'deals': Deal.objects.count() if permissions.has_perm('registry.view_deal') else None,
        'companies': Company.objects.count() if permissions.has_perm('registry.view_company') else None,
        'documents': Document.objects.count() if permissions.has_perm('registry.view_document') else None,
    }
    return render(request, 'registry/home.html', {'counts': counts, 'active': 'home'})

@permission_required('registry.view_shipment', raise_exception=True)
def shipments(request):
    query = request.GET.get('q', '').strip()
    queryset = Shipment.objects.select_related('deal', 'deal__seller', 'deal__buyer', 'deal__product', 'origin', 'destination')
    if query:
        condition = Q(wagon_number__icontains=query) | Q(waybill_number__icontains=query) | Q(deal__reference__icontains=query) | Q(incoming_invoice__icontains=query) | Q(outgoing_invoice__icontains=query)
        if request.user.has_perm('registry.view_deal'):
            condition |= Q(deal__seller__name__icontains=query) | Q(deal__buyer__name__icontains=query) | Q(deal__chain_legs__seller__name__icontains=query) | Q(deal__chain_legs__buyer__name__icontains=query) | Q(deal__chain_legs__reference__icontains=query)
        queryset = queryset.filter(condition).distinct()
    page = Paginator(queryset, 50).get_page(request.GET.get('page'))
    return render(request, 'registry/shipments.html', {'page': page, 'query': query, 'active': 'shipments'})

@permission_required('registry.view_deal', raise_exception=True)
def deals(request):
    query = request.GET.get('q', '').strip()
    queryset = Deal.objects.select_related('seller', 'buyer', 'product')
    if query:
        queryset = queryset.filter(Q(reference__icontains=query) | Q(external_id__icontains=query) | Q(seller__name__icontains=query) | Q(buyer__name__icontains=query)).distinct()
    page = Paginator(queryset, 50).get_page(request.GET.get('page'))
    return render(request, 'registry/deals.html', {'page': page, 'query': query, 'active': 'deals'})

@permission_required('registry.view_company', raise_exception=True)
def companies(request):
    query = request.GET.get('q', '').strip()
    queryset = Company.objects.filter(name__icontains=query)
    return render(request, 'registry/companies.html', {'page': Paginator(queryset, 50).get_page(request.GET.get('page')), 'query': query, 'active': 'companies'})

REFERENCES = {
    'companies': ('Компании', Company, ['name', 'name_en', 'company_type', 'okpo', 'phone', 'email', 'active'], ['name', 'name_en', 'okpo']),
    'locations': ('Узлы транспортировки', Location, ['name', 'name_en', 'country', 'delivery_by', 'code', 'railway', 'bordering_country', 'border_node', 'active'], ['name', 'name_en', 'code']),
    'routes': ('Маршруты', Route, ['origin', 'departure_railway', 'destination', 'destination_railway', 'distance', 'days', 'active'], ['origin__name', 'destination__name']),
    'terminals': ('Терминалы', Terminal, ['name', 'name_en', 'company', 'country', 'address', 'active'], ['name', 'name_en']),
    'tanks': ('Резервуары', Tank, ['name', 'terminal', 'company', 'max_volume', 'active'], ['name', 'terminal__name']),
    'products': ('Продукты', Product, ['name', 'name_en', 'gng', 'etsng', 'active'], ['name', 'name_en', 'gng', 'etsng']),
    'vessels': ('Танкеры', Vessel, ['name', 'imo', 'max_volume', 'flag', 'active'], ['name', 'imo']),
    'operations': ('Операции', Operation, ['name', 'short_name', 'code', 'active'], ['name', 'short_name', 'code']),
    'countries': ('Страны', Country, ['name', 'name_en', 'railway_short', 'active'], ['name', 'name_en']),
    'employees': ('Сотрудники', Employee, ['name', 'short_name', 'name_en', 'short_name_en', 'position', 'position_en', 'active'], ['name', 'short_name', 'name_en']),
    'incoterms': ('Инкотермс', Incoterm, ['name', 'active'], ['name']),
}

@login_required
def reference_list(request, slug):
    if slug not in REFERENCES:
        raise Http404
    title, model, columns, search = REFERENCES[slug]
    if not request.user.has_perm(f'registry.view_{model._meta.model_name}'):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied
    query = request.GET.get('q', '').strip()
    queryset = model.objects.all().order_by('pk')
    if query:
        condition = Q()
        for field in search:
            condition |= Q(**{f'{field}__icontains': query})
        queryset = queryset.filter(condition)
    status = request.GET.get('status', '')
    if status in ('active', 'inactive'):
        queryset = queryset.filter(active=(status == 'active'))
    okpo = request.GET.get('okpo', '').strip() if model is Company else ''
    if okpo:
        queryset = queryset.filter(okpo__icontains=okpo)
    company_type = request.GET.get('company_type', '').strip() if model is Company else ''
    if company_type:
        queryset = queryset.filter(company_type__icontains=company_type)
    foreign = [name for name in columns if model._meta.get_field(name).many_to_one]
    if foreign: queryset = queryset.select_related(*foreign)
    page = Paginator(queryset, 50).get_page(request.GET.get('page'))
    rows = []
    for obj in page:
        values = []
        for name in columns:
            value = getattr(obj, name)
            values.append('Да' if value is True else 'Нет' if value is False else '—' if value is None or value == '' else str(value))
        rows.append((obj.pk, values))
    params = request.GET.copy()
    params.pop('page', None)
    return render(request, 'registry/reference.html', {'heading': title, 'page': page, 'query': query, 'status': status, 'okpo': okpo, 'company_type': company_type, 'query_params': params.urlencode(), 'columns': [model._meta.get_field(name).verbose_name for name in columns], 'rows': rows, 'model_name': model._meta.model_name, 'can_add': request.user.is_staff and request.user.has_perm(f'registry.add_{model._meta.model_name}'), 'is_staff': request.user.is_staff})

@permission_required('registry.view_document', raise_exception=True)
def download_document(request, pk):
    document = get_object_or_404(Document, pk=pk)
    try:
        file = document.file.open('rb')
    except FileNotFoundError:
        raise Http404('Файл не найден')
    return FileResponse(file, as_attachment=True, filename=document.name)
