import tempfile
from django.contrib.auth.models import Permission, User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from .admin import DocumentForm
from .models import Company, Deal, DealChainLeg, Document, Product, Shipment
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class RegistryTests(TestCase):
    def setUp(self):
        seller = Company.objects.create(name='Продавец')
        buyer = Company.objects.create(name='Покупатель')
        product = Product.objects.create(name='Товар')
        deal = Deal.objects.create(reference='Д1', seller=seller, buyer=buyer, product=product)
        self.shipment = Shipment.objects.create(deal=deal, wagon_number='12345678')
        self.doc = Document.objects.create(file=SimpleUploadedFile('invoice.pdf', b'example'))
        self.doc.shipments.add(self.shipment)

    def test_document_access_requires_permission(self):
        user = User.objects.create_user(username='reader', password='password')
        self.client.force_login(user)
        url = f'/documents/{self.doc.pk}/download/'
        self.assertEqual(self.client.get(url).status_code, 403)
        user.user_permissions.add(Permission.objects.get(codename='view_document'))
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_identical_upload_is_rejected(self):
        form = DocumentForm(data={'name': 'copy'}, files={'file': SimpleUploadedFile('copy.pdf', b'example')})
        self.assertFalse(form.is_valid())
        self.assertIn('file', form.errors)

    def test_document_can_be_linked_to_multiple_shipments(self):
        other = Shipment.objects.create(deal=self.shipment.deal, wagon_number='87654321')
        self.doc.shipments.add(other)
        self.doc.shipments.remove(self.shipment)
        self.assertEqual(list(self.doc.shipments.all()), [other])

    def test_chain_order_and_validation(self):
        deal = self.shipment.deal
        intermediary = Company.objects.create(name='Посредник')
        DealChainLeg.objects.create(deal=deal, position=2, seller=intermediary, buyer=deal.buyer)
        DealChainLeg.objects.create(deal=deal, position=1, seller=deal.seller, buyer=intermediary)
        self.assertEqual(list(deal.chain_legs.values_list('position', flat=True)), [1, 2])
        invalid = DealChainLeg(deal=deal, position=3, seller=intermediary, buyer=intermediary)
        with self.assertRaises(ValidationError): invalid.full_clean()
        with self.assertRaises(IntegrityError), transaction.atomic():
            DealChainLeg.objects.create(deal=deal, position=1, seller=deal.seller, buyer=deal.buyer)
