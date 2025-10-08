from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.db import transaction
from .models import Sale, Order, Textile, Payment
from .utils.email_service import (
    send_order_confirmation_email,
    send_order_status_update_email,
    send_payment_success_email,
)
import logging

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Sale)
def handle_sale_creation(sender, instance, created, **kwargs):
    """
    Handle sale creation - reduce textile stock and send confirmation email
    """
    if created:
        # Reduce textile stock
        with transaction.atomic():
            textile = Textile.objects.select_for_update().get(id=instance.textile.id)
            if textile.quantity >= instance.quantity:
                textile.quantity -= instance.quantity
                textile.save()
                logger.info(f"Reduced stock for {textile.name} by {instance.quantity}")
            else:
                logger.warning(f"Insufficient stock for {textile.name}. Available: {textile.quantity}, Required: {instance.quantity}")
        
        # Send confirmation email
        send_order_confirmation_email(instance.user, instance)


@receiver(pre_save, sender=Sale)
def handle_sale_status_change(sender, instance, **kwargs):
    """
    Handle sale status changes - restore stock if cancelled
    """
    if instance.pk:  # Only for existing instances
        try:
            old_instance = Sale.objects.get(pk=instance.pk)
            old_status = old_instance.status
            new_status = instance.status
            
            # If sale is being cancelled, restore stock
            if old_status != 'cancelled' and new_status == 'cancelled':
                with transaction.atomic():
                    textile = Textile.objects.select_for_update().get(id=instance.textile.id)
                    textile.quantity += instance.quantity
                    textile.save()
                    logger.info(f"Restored stock for {textile.name} by {instance.quantity} due to sale cancellation")
            
            # Send status update email if status changed
            if old_status != new_status:
                send_order_status_update_email(instance.user, instance, old_status, new_status)
                
        except Sale.DoesNotExist:
            pass


@receiver(pre_save, sender=Order)
def handle_order_status_change(sender, instance, **kwargs):
    """
    Handle order status changes - increase stock when received
    """
    if instance.pk:  # Only for existing instances
        try:
            old_instance = Order.objects.get(pk=instance.pk)
            old_status = old_instance.status
            new_status = instance.status
            
            # If order status changed to 'received', increase textile stock
            if old_status != 'received' and new_status == 'received':
                with transaction.atomic():
                    textile = Textile.objects.select_for_update().get(id=instance.textile.id)
                    textile.quantity += instance.quantity
                    textile.save()
                    logger.info(f"Increased stock for {textile.name} by {instance.quantity} due to order receipt")
                    
        except Order.DoesNotExist:
            pass


@receiver(pre_save, sender=Payment)
def handle_payment_completed(sender, instance, **kwargs):
    """
    Send payment success email when a payment transitions to completed
    """
    try:
        if instance.pk:
            old = Payment.objects.get(pk=instance.pk)
            was_completed = (old.status == 'completed')
        else:
            was_completed = False

        will_be_completed = (instance.status == 'completed')
        if will_be_completed and not was_completed:
            # Send email to sale.user
            send_payment_success_email(instance.sale.user, instance.sale, instance)
    except Payment.DoesNotExist:
        pass
