import hashlib
from pathlib import Path
from django.core.exceptions import ValidationError
from django.db import models, transaction


class Company(models.Model):
    name = models.CharField('Название', max_length=255, unique=True)
    name_en = models.CharField('Название на английском', max_length=255, blank=True)
    company_type = models.CharField('Тип', max_length=100, blank=True)
    okpo = models.CharField('ОКПО', max_length=40, blank=True)
    contact_person = models.CharField('Контактное лицо', max_length=255, blank=True)
    phone = models.CharField('Телефон', max_length=100, blank=True)
    email = models.EmailField('Электронная почта', blank=True)
    address = models.TextField('Адрес', blank=True)
    is_group = models.BooleanField('Компания группы', default=False)
    active = models.BooleanField('Действует', default=True)

    def __str__(self): return self.name
    class Meta:
        verbose_name = 'компания'
        verbose_name_plural = 'компании'
        ordering = ['name']


class Product(models.Model):
    name = models.CharField('Наименование', max_length=255, unique=True)
    name_en = models.CharField('Название на английском', max_length=255, blank=True)
    gng = models.CharField('Код ГНГ', max_length=40, blank=True)
    etsng = models.CharField('Код ЕТСНГ', max_length=40, blank=True)
    active = models.BooleanField('Действует', default=True)
    def __str__(self): return self.name
    class Meta:
        verbose_name = 'товар'
        verbose_name_plural = 'товары'
        ordering = ['name']


class Location(models.Model):
    name = models.CharField('Название', max_length=255)
    code = models.CharField('Код', max_length=50, blank=True)
    country = models.CharField('Страна', max_length=100, blank=True)
    name_en = models.CharField('Название на английском', max_length=255, blank=True)
    delivery_by = models.CharField('Тип транспорта', max_length=100, blank=True)
    railway = models.CharField('Железная дорога', max_length=150, blank=True)
    bordering_country = models.CharField('Сопредельная страна', max_length=100, blank=True)
    border_node = models.BooleanField('Пограничный узел', default=False)
    active = models.BooleanField('Действует', default=True)
    def __str__(self): return f'{self.name} ({self.code})' if self.code else self.name
    class Meta:
        verbose_name = 'станция или место'
        verbose_name_plural = 'станции и места'
        ordering = ['name']


class Country(models.Model):
    name = models.CharField('Название на русском', max_length=200)
    name_en = models.CharField('Название на английском', max_length=200, blank=True)
    railway_short = models.CharField('Краткое название железной дороги', max_length=100, blank=True)
    active = models.BooleanField('Действует', default=True)
    def __str__(self): return self.name
    class Meta:
        verbose_name = 'страна'
        verbose_name_plural = 'страны'
        ordering = ['name']

class Route(models.Model):
    origin = models.ForeignKey(Location, models.PROTECT, related_name='routes_from', verbose_name='Пункт отправления')
    destination = models.ForeignKey(Location, models.PROTECT, related_name='routes_to', verbose_name='Пункт назначения')
    departure_railway = models.CharField('Железная дорога отправления', max_length=150, blank=True)
    destination_railway = models.CharField('Железная дорога назначения', max_length=150, blank=True)
    distance = models.DecimalField('Расстояние, км', max_digits=12, decimal_places=2, null=True, blank=True)
    days = models.PositiveIntegerField('Дней в пути', null=True, blank=True)
    active = models.BooleanField('Действует', default=True)
    def __str__(self): return f'{self.origin} → {self.destination}'
    class Meta:
        verbose_name = 'маршрут'
        verbose_name_plural = 'маршруты'

class Terminal(models.Model):
    name = models.CharField('Название на русском', max_length=200)
    name_en = models.CharField('Название на английском', max_length=200, blank=True)
    company = models.ForeignKey(Company, models.PROTECT, null=True, blank=True, verbose_name='Юридическое лицо')
    country = models.ForeignKey(Country, models.PROTECT, null=True, blank=True, verbose_name='Страна')
    address = models.TextField('Адрес', blank=True)
    active = models.BooleanField('Действует', default=True)
    def __str__(self): return self.name
    class Meta:
        verbose_name = 'терминал'
        verbose_name_plural = 'терминалы'
        ordering = ['name']

class Tank(models.Model):
    name = models.CharField('Название', max_length=200)
    terminal = models.ForeignKey(Terminal, models.PROTECT, verbose_name='Терминал')
    company = models.ForeignKey(Company, models.PROTECT, null=True, blank=True, verbose_name='Юридическое лицо')
    max_volume = models.DecimalField('Максимальный объём, м³', max_digits=14, decimal_places=3, null=True, blank=True)
    active = models.BooleanField('Действует', default=True)
    def __str__(self): return self.name
    class Meta:
        verbose_name = 'резервуар'
        verbose_name_plural = 'резервуары'
        ordering = ['name']

class Vessel(models.Model):
    name = models.CharField('Название', max_length=200)
    imo = models.CharField('Номер IMO', max_length=40, blank=True)
    max_volume = models.DecimalField('Максимальный объём, м³', max_digits=14, decimal_places=3, null=True, blank=True)
    flag = models.ForeignKey(Country, models.PROTECT, null=True, blank=True, verbose_name='Флаг')
    active = models.BooleanField('Действует', default=True)
    def __str__(self): return self.name
    class Meta:
        verbose_name = 'танкер'
        verbose_name_plural = 'танкеры'
        ordering = ['name']

class Operation(models.Model):
    name = models.CharField('Полное название', max_length=255)
    short_name = models.CharField('Краткое название', max_length=150, blank=True)
    code = models.CharField('Код', max_length=50, blank=True)
    active = models.BooleanField('Действует', default=True)
    def __str__(self): return self.name
    class Meta:
        verbose_name = 'операция'
        verbose_name_plural = 'операции'
        ordering = ['name']

class Employee(models.Model):
    name = models.CharField('Полное имя на русском', max_length=255)
    short_name = models.CharField('Краткое имя на русском', max_length=255, blank=True)
    name_en = models.CharField('Полное имя на английском', max_length=255, blank=True)
    short_name_en = models.CharField('Краткое имя на английском', max_length=255, blank=True)
    position = models.CharField('Должность на русском', max_length=255, blank=True)
    position_en = models.CharField('Должность на английском', max_length=255, blank=True)
    active = models.BooleanField('Действует', default=True)
    def __str__(self): return self.name
    class Meta:
        verbose_name = 'сотрудник'
        verbose_name_plural = 'сотрудники'
        ordering = ['name']

class Incoterm(models.Model):
    name = models.CharField('Название', max_length=100, unique=True)
    active = models.BooleanField('Действует', default=True)
    def __str__(self): return self.name
    class Meta:
        verbose_name = 'инкотермс'
        verbose_name_plural = 'инкотермс'
        ordering = ['name']


class Deal(models.Model):
    reference = models.CharField('Номер дополнения / сделки', max_length=120)
    external_id = models.CharField('ID в Идеале / Эвклиде', max_length=80, blank=True, db_index=True)
    contract = models.CharField('Контракт', max_length=200, blank=True)
    seller = models.ForeignKey(Company, models.PROTECT, related_name='sales', verbose_name='Продавец')
    buyer = models.ForeignKey(Company, models.PROTECT, related_name='purchases', verbose_name='Покупатель')
    product = models.ForeignKey(Product, models.PROTECT, verbose_name='Товар')
    quantity = models.DecimalField('Объём, т', max_digits=16, decimal_places=3, null=True, blank=True)
    start_date = models.DateField('Начало', null=True, blank=True)
    end_date = models.DateField('Окончание', null=True, blank=True)
    status = models.CharField('Статус', max_length=100, blank=True)
    comment = models.TextField('Комментарий', blank=True)
    def __str__(self): return self.reference
    class Meta:
        verbose_name = 'сделка / дополнение'
        verbose_name_plural = 'сделки и дополнения'
        ordering = ['-id']


class Shipment(models.Model):
    deal = models.ForeignKey(Deal, models.PROTECT, related_name='shipments', verbose_name='Сделка')
    wagon_number = models.CharField('Номер вагона', max_length=40, db_index=True, blank=True)
    waybill_number = models.CharField('Номер накладной', max_length=100, blank=True, db_index=True)
    waybill_date = models.DateField('Дата накладной', null=True, blank=True)
    quantity = models.DecimalField('Вес, т', max_digits=16, decimal_places=3, null=True, blank=True)
    origin = models.ForeignKey(Location, models.PROTECT, related_name='departures', null=True, blank=True, verbose_name='Станция отправления')
    destination = models.ForeignKey(Location, models.PROTECT, related_name='arrivals', null=True, blank=True, verbose_name='Станция назначения')
    arrival_date = models.DateField('Дата прибытия', null=True, blank=True)
    incoming_invoice = models.CharField('Входящий инвойс', max_length=160, blank=True)
    outgoing_invoice = models.CharField('Исходящий инвойс', max_length=160, blank=True)
    comment = models.TextField('Комментарий', blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    def __str__(self): return f'Отгрузка {self.pk}: {self.wagon_number or self.waybill_number or self.deal}'
    class Meta:
        verbose_name = 'отгрузка'
        verbose_name_plural = 'отгрузки'
        ordering = ['-id']


class DealChainLeg(models.Model):
    deal = models.ForeignKey(Deal, models.CASCADE, related_name='chain_legs', verbose_name='Сделка')
    position = models.PositiveIntegerField('Порядок')
    seller = models.ForeignKey(Company, models.PROTECT, related_name='chain_sales', verbose_name='Продавец')
    buyer = models.ForeignKey(Company, models.PROTECT, related_name='chain_purchases', verbose_name='Покупатель')
    reference = models.CharField('Внутреннее дополнение', max_length=200, blank=True)
    incoterms = models.CharField('Инкотермс', max_length=100, blank=True)
    basis = models.CharField('Базис', max_length=255, blank=True)
    comment = models.TextField('Комментарий', blank=True)

    def clean(self):
        super().clean()
        if self.seller_id and self.seller_id == self.buyer_id:
            raise ValidationError({'buyer': 'Продавец и покупатель должны быть разными компаниями.'})

    def __str__(self):
        return f'{self.position}. {self.seller} → {self.buyer}'

    class Meta:
        verbose_name = 'звено цепочки'
        verbose_name_plural = 'звенья цепочки'
        ordering = ['position', 'id']
        constraints = [models.UniqueConstraint(fields=['deal', 'position'], name='unique_deal_chain_position')]


def document_path(instance, filename):
    return f'documents/{instance.sha256[:2]}/{instance.sha256}'


class Document(models.Model):
    sha256 = models.CharField('SHA-256', max_length=64, unique=True, editable=False)
    file = models.FileField('Файл', upload_to=document_path, max_length=255)
    name = models.CharField('Имя файла', max_length=255, blank=True)
    size = models.PositiveBigIntegerField('Размер', editable=False)
    shipments = models.ManyToManyField(Shipment, related_name='documents', verbose_name='Отгрузки', blank=True)
    created_at = models.DateTimeField('Загружен', auto_now_add=True)
    def __str__(self): return self.name
    def save(self, *args, **kwargs):
        if self.pk and self.file and not self.file._committed:
            raise ValidationError('Изменение файла запрещено: загрузите новый документ.')
        if not self.pk:
            if not self.file: raise ValidationError('Выберите файл.')
            digest = hashlib.sha256()
            for chunk in self.file.chunks(): digest.update(chunk)
            self.file.seek(0)
            self.sha256 = digest.hexdigest()
            self.size = self.file.size
            self.name = self.name or Path(self.file.name).name
            if Document.objects.filter(sha256=self.sha256).exists():
                raise ValidationError('Такой файл уже загружен. Добавьте отгрузку к существующему документу.')
        super().save(*args, **kwargs)
    class Meta:
        verbose_name = 'документ'
        verbose_name_plural = 'документы'
        ordering = ['-id']
