from django.contrib.auth.decorators import permission_required, login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render
from .models import Company, Deal, Document, Product, Shipment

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

@permission_required('registry.view_document', raise_exception=True)
def download_document(request, pk):
    document = get_object_or_404(Document, pk=pk)
    try:
        file = document.file.open('rb')
    except FileNotFoundError:
        raise Http404('Файл не найден')
    return FileResponse(file, as_attachment=True, filename=document.name)
