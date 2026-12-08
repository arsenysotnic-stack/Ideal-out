import hashlib
from django import forms
from django.contrib import admin, messages
from django.core.exceptions import ValidationError
from django.db.models import Prefetch
from django.utils.html import format_html
from .models import Company, Product, Location, Deal, DealChainLeg, Shipment, Document, Country, Route, Terminal, Tank, Vessel, Operation, Employee, Incoterm

admin.site.site_header = 'Торговый реестр'
admin.site.site_title = 'Торговый реестр'
admin.site.index_title = 'Рабочие разделы'

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_group', 'active')
    list_filter = ('is_group', 'active')
    search_fields = ('name',)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    search_fields = ('name',)

@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'country')
    search_fields = ('name', 'code', 'country')

@admin.register(Country, Route, Terminal, Tank, Vessel, Operation, Employee, Incoterm)
class ReferenceAdmin(admin.ModelAdmin):
    list_per_page = 50

class DealChainLegInline(admin.TabularInline):
    model = DealChainLeg
    extra = 0
    autocomplete_fields = ('seller', 'buyer')
    ordering = ('position',)

@admin.register(Deal)
class DealAdmin(admin.ModelAdmin):
    list_display = ('reference', 'external_id', 'seller', 'buyer', 'product', 'quantity', 'status')
    search_fields = ('reference', 'external_id', 'contract', 'seller__name', 'buyer__name')
    list_filter = ('status', 'product')
    autocomplete_fields = ('seller', 'buyer', 'product')
    list_select_related = ('seller', 'buyer', 'product')
    inlines = [DealChainLegInline]

@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'deal', 'wagon_number', 'waybill_number', 'waybill_date', 'quantity', 'incoming_invoice', 'outgoing_invoice')
    search_fields = ('wagon_number', 'waybill_number', 'deal__reference', 'deal__external_id', 'incoming_invoice', 'outgoing_invoice')
    list_filter = ('waybill_date', 'arrival_date', 'deal__product', 'deal__status')
    autocomplete_fields = ('deal', 'origin', 'destination')
    list_select_related = ('deal',)
    list_per_page = 50

    def get_list_display(self, request):
        fields = super().get_list_display(request)
        if request.user.has_perm('registry.view_deal') or request.user.has_perm('registry.change_deal'):
            return (*fields, 'chain_display')
        return fields

    def get_search_fields(self, request):
        fields = super().get_search_fields(request)
        if request.user.has_perm('registry.view_deal') or request.user.has_perm('registry.change_deal'):
            return (*fields, 'deal__seller__name', 'deal__buyer__name',
                    'deal__chain_legs__seller__name', 'deal__chain_legs__buyer__name',
                    'deal__chain_legs__reference')
        return fields

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.has_perm('registry.view_deal') or request.user.has_perm('registry.change_deal'):
            queryset = queryset.prefetch_related(Prefetch(
                'deal__chain_legs', queryset=DealChainLeg.objects.select_related('seller', 'buyer')))
        return queryset

    @admin.display(description='Цепочка')
    def chain_display(self, shipment):
        legs = list(shipment.deal.chain_legs.all())
        if not legs:
            return 'Не указана'
        return ' | '.join(f'{leg.seller} → {leg.buyer}' for leg in legs)

class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = '__all__'
        widgets = {'file': forms.FileInput}
    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file and not self.instance.pk:
            digest = hashlib.sha256()
            for chunk in file.chunks(): digest.update(chunk)
            file.seek(0)
            if Document.objects.filter(sha256=digest.hexdigest()).exists():
                raise ValidationError('Этот файл уже загружен. Прикрепите отгрузку к существующему документу.')
        return file

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    form = DocumentForm
    list_display = ('name', 'size', 'created_at', 'download')
    search_fields = ('name', 'shipments__wagon_number', 'shipments__waybill_number')
    autocomplete_fields = ('shipments',)
    readonly_fields = ('download',)
    def get_readonly_fields(self, request, obj=None):
        return ('file', 'download') if obj else ('download',)
    @admin.display(description='Файл')
    def download(self, obj):
        return format_html('<a href="/documents/{}/download/">Скачать</a>', obj.pk) if obj.pk else 'Сначала сохраните документ'

