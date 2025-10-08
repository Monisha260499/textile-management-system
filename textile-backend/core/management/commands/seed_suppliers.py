from django.core.management.base import BaseCommand
from core.models import Supplier

SAMPLE_SUPPLIERS = [
    {
        "name": "A1 Fabrics Pvt Ltd",
        "contact_email": "sales@a1fabrics.com",
        "phone": "+91-98765-00001",
        "address": "No.12, Textile Nagar, Tiruppur, TN 641601",
    },
    {
        "name": "SilkRoute Exports",
        "contact_email": "info@silkroute.in",
        "phone": "+91-98765-00002",
        "address": "45, Market Road, Varanasi, UP 221001",
    },
    {
        "name": "WoolWorks Co.",
        "contact_email": "support@woolworks.co",
        "phone": "+91-98765-00003",
        "address": "88, Hill Street, Ludhiana, PB 141001",
    },
    {
        "name": "Linen Loft",
        "contact_email": "hello@linenloft.com",
        "phone": "+91-98765-00004",
        "address": "21, Green Park, Bhilwara, RJ 311001",
    },
    {
        "name": "PolyTex Industries",
        "contact_email": "contact@polytex.in",
        "phone": "+91-98765-00005",
        "address": "7, Industrial Estate, Surat, GJ 395003",
    },
    {
        "name": "DenimHub Traders",
        "contact_email": "orders@denimhub.com",
        "phone": "+91-98765-00006",
        "address": "33, Blue Lane, Ahmedabad, GJ 380001",
    },
]


class Command(BaseCommand):
    help = "Seed the database with sample suppliers"

    def handle(self, *args, **options):
        created = 0
        for data in SAMPLE_SUPPLIERS:
            supplier, was_created = Supplier.objects.get_or_create(
                name=data["name"],
                defaults={
                    "contact_email": data["contact_email"],
                    "phone": data["phone"],
                    "address": data["address"],
                },
            )
            if was_created:
                created += 1
        self.stdout.write(self.style.SUCCESS(f"Seeding complete. Created {created} new suppliers. Total suppliers: {Supplier.objects.count()}"))
