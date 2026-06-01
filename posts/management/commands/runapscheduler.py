import logging
from django.conf import settings
from django.core.management.base import BaseCommand
from django_apscheduler.jobstores import DjangoJobStore
from django_apscheduler.models import DjangoJobExecution
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from django.core.mail import send_mail
from django.contrib.auth.models import User
from posts.models import Post
from datetime import timedelta, datetime
from django.utils import timezone

logger = logging.getLogger(__name__)


def weekly_newsletter():
    """Отправка еженедельной рассылки с новыми объявлениями"""
    week_ago = timezone.now() - timedelta(days=7)
    new_posts = Post.objects.filter(created_at__gte=week_ago).count()

    users = User.objects.filter(is_active=True)
    for user in users:
        if user.email:
            send_mail(
                subject='Новые объявления за неделю',
                message=f'За последнюю неделю на сайте появилось {new_posts} новых объявлений.\n\nПосмотрите их: http://127.0.0.1:8000/posts/',
                from_email=None,
                recipient_list=[user.email],
                fail_silently=True,
            )


def delete_old_job_executions(max_age=604_800):
    """Удаляет старые записи о выполнении задач"""
    DjangoJobExecution.objects.delete_old_job_executions(max_age)


class Command(BaseCommand):
    help = "Запуск планировщика задач"

    def handle(self, *args, **options):
        scheduler = BlockingScheduler(timezone=settings.TIME_ZONE)
        scheduler.add_jobstore(DjangoJobStore(), "default")

        # Рассылка каждую неделю в понедельник в 8:00
        scheduler.add_job(
            weekly_newsletter,
            trigger=CronTrigger(day_of_week="mon", hour="8", minute="0"),
            id="weekly_newsletter",
            max_instances=1,
            replace_existing=True,
        )
        logger.info("Добавлена задача 'weekly_newsletter'")

        # Удаление старых записей раз в неделю
        scheduler.add_job(
            delete_old_job_executions,
            trigger=CronTrigger(day_of_week="mon", hour="0", minute="0"),
            id="delete_old_job_executions",
            max_instances=1,
            replace_existing=True,
        )
        logger.info("Добавлена задача 'delete_old_job_executions'")

        try:
            logger.info("Запуск планировщика...")
            scheduler.start()
        except KeyboardInterrupt:
            logger.info("Остановка планировщика...")
            scheduler.shutdown()
            logger.info("Планировщик остановлен")