from django.core.management.base import BaseCommand
from decimal import Decimal
from core.models import Supplier, Textile

SAMPLE_TEXTILES = [
    {
        "name": "Premium Cotton Fabric",
        "type": "cotton",
        "price": Decimal("299.00"),
        "quantity": 120,
        "description": "Soft and breathable 100% premium cotton for shirts and kurtas.",
        "image_url": "https://images.unsplash.com/photo-1581783898377-9b6b28b3b7b3?q=80&w=1200&auto=format&fit=crop",
    },
    {
        "name": "Silk Saree Material",
        "type": "silk",
        "price": Decimal("1599.00"),
        "quantity": 40,
        "description": "Rich silk with elegant sheen, perfect for festive wear.",
        "image_url": "https://images.unsplash.com/photo-1642356492279-89d3f3d7d2f4?q=80&w=1200&auto=format&fit=crop",
    },
    {
        "name": "Warm Wool Blend",
        "type": "wool",
        "price": Decimal("799.00"),
        "quantity": 60,
        "description": "Cozy wool blend suitable for winter coats and sweaters.",
        "image_url": "https://images.unsplash.com/photo-1618255989932-1c3f0da9df31?q=80&w=1200&auto=format&fit=crop",
    },
    {
        "name": "Fine Linen Cloth",
        "type": "linen",
        "price": Decimal("899.00"),
        "quantity": 80,
        "description": "Cool and crisp linen fabric ideal for summer outfits.",
        "image_url": "https://images.unsplash.com/photo-1599940824399-b87987ceb72a?q=80&w=1200&auto=format&fit=crop",
    },
    {
        "name": "Classic Denim",
        "type": "denim",
        "price": Decimal("699.00"),
        "quantity": 100,
        "description": "Durable denim suitable for jeans and jackets.",
        "image_url": "https://images.unsplash.com/photo-1512436991641-6745cdb1723f?q=80&w=1200&auto=format&fit=crop",
    },
]

class Command(BaseCommand):
    help = "Seed the database with sample textiles including image URLs"

    def handle(self, *args, **options):
        supplier = Supplier.objects.first()
        if not supplier:
            supplier = Supplier.objects.create(
                name="Default Supplier",
                contact_email="supplier@example.com",
                phone="+91-99999-00000",
                address="Industrial Area, City, PIN",
            )
            self.stdout.write(self.style.WARNING("No suppliers found. Created a default supplier."))

        created = 0
        for data in SAMPLE_TEXTILES:
            textile, was_created = Textile.objects.get_or_create(
                name=data["name"],
                defaults={
                    "type": data["type"],
                    "price": data["price"],
                    "quantity": data["quantity"],
                    "description": data["description"],
                    "image_url": data["image_url"],
                    "supplier": supplier,
                }
            )
            if was_created:
                created += 1
        self.stdout.write(self.style.SUCCESS(f"Seeding complete. Created {created} new textiles. Total textiles: {Textile.objects.count()}"))
