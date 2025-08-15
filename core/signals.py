import logging

from django.dispatch import receiver

from core.models import CustomUser
from django_bouncy.signals import feedback
from django_bouncy.models import Bounce, Complaint
from django.db.models.signals import post_save

logger = logging.getLogger(__name__)


@receiver(feedback, sender=Bounce)
def process_feedback(sender, **kwargs):
    """
    Process a bounce received from Amazon SES
    """
    instance = kwargs['instance']
    if instance.hard:
        user = CustomUser.objects.filter(email__iexact=instance.address).first()
        if user:
            logger.warning(f'Unsubscribing {user} ({user.email}) due to bounce')
            user.receiving_email = False
            user.save(update_fields=['receiving_email'])
        else:
            logger.warning(f'Received a bounce for unknown user {instance.address}')


@receiver(feedback, sender=Complaint)
def process_complaint(sender, **kwargs):
    """
    Process a complaint received from Amazon SES
    """
    instance = kwargs['instance']
    if instance.hard:
        user = CustomUser.objects.filter(email__iexact=instance.address).first()
        if user:
            logger.warning(f'Unsubscribing {user} ({user.email}) due to complaint')
            user.receiving_email = False
            user.save(update_fields=['receiving_email'])
        else:
            logger.warning(f'Received a complaint for unknown user {instance.address}')
