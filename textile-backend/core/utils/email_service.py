from django.core.mail import send_mail
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


def send_order_confirmation_email(user, sale):
    """
    Send order confirmation email to customer
    """
    try:
        subject = f"Order Confirmation - #{sale.id}"
        message = f"""
        Hi {user.first_name or user.username},
        
        Your order #{sale.id} has been received. Thanks for purchasing!
        
        Order Details:
        - Product: {sale.textile.name}
        - Quantity: {sale.quantity}
        - Total Price: ${sale.total_price}
        - Status: {sale.get_status_display()}
        
        We will notify you once your order is shipped.
        
        Thank you for choosing our textile store!
        
        Best regards,
        Textile E-commerce Team
        """
        
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [user.email]
        
        send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=recipient_list,
            fail_silently=False,
        )
        
        logger.info(f"Order confirmation email sent to {user.email} for sale #{sale.id}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send order confirmation email: {str(e)}")
        return False


def send_payment_success_email(user, sale, payment):
    """
    Send payment success email to customer
    """
    try:
        subject = f"Payment Successful - Order #{sale.id}"
        message = f"""
        Hi {user.first_name or user.username},
        
        Your payment for order #{sale.id} was successful.
        
        Order Details:
        - Product: {sale.textile.name}
        - Quantity: {sale.quantity}
        - Total Paid: ${sale.total_price}
        - Payment Method: {payment.method}
        - Transaction ID: {payment.transaction_id or 'N/A'}
        
        Thank you for your purchase!
        
        Best regards,
        Textile E-commerce Team
        """
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [user.email]
        send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=recipient_list,
            fail_silently=False,
        )
        logger.info(f"Payment success email sent to {user.email} for sale #{sale.id}")
        return True
    except Exception as e:
        logger.error(f"Failed to send payment success email: {str(e)}")
        return False


def send_order_status_update_email(user, sale, old_status, new_status):
    """
    Send order status update email to customer
    """
    try:
        subject = f"Order Status Update - #{sale.id}"
        message = f"""
        Hi {user.first_name or user.username},
        
        Your order #{sale.id} status has been updated.
        
        Previous Status: {old_status}
        Current Status: {new_status}
        
        Order Details:
        - Product: {sale.textile.name}
        - Quantity: {sale.quantity}
        - Total Price: ${sale.total_price}
        
        Thank you for your patience!
        
        Best regards,
        Textile E-commerce Team
        """
        
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [user.email]
        
        send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=recipient_list,
            fail_silently=False,
        )
        
        logger.info(f"Order status update email sent to {user.email} for sale #{sale.id}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send order status update email: {str(e)}")
        return False
