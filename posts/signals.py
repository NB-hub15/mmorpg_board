from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from .models import Reply


@receiver(post_save, sender=Reply)
def notify_author_on_reply(sender, instance, created, **kwargs):
    if created:
        send_mail(
            subject=f'Новый отклик на ваше объявление: {instance.post.title}',
            message=f'Пользователь {instance.author.username} оставил отклик:\n\n{instance.text}',
            from_email=None,
            recipient_list=[instance.post.author.email],
            fail_silently=True,
        )