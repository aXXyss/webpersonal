from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db.models import Max, Q
from django.utils import timezone

from helpdesk.models import ChatMessage
from whatsbot.models import Conversacion


class Command(BaseCommand):
    help = (
        "Elimina las conversaciones del chat web y del asistente de WhatsApp "
        "con mas de N dias (por defecto 90)."
    )

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=90)
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        limite = timezone.now() - timedelta(days=options["days"])

        # Chat web: por mensaje
        web = ChatMessage.objects.filter(created__lt=limite)
        total_web = web.count()

        # WhatsApp: se borra la conversacion entera (numero, nombre y mensajes)
        # cuando su ultimo mensaje es anterior al limite.
        wa = Conversacion.objects.annotate(ultimo=Max("mensajes__creado")).filter(
            Q(ultimo__lt=limite) | Q(ultimo__isnull=True, creada__lt=limite)
        )
        total_wa = wa.count()

        if options["dry_run"]:
            self.stdout.write(
                f"[dry-run] Chat web: {total_web} mensajes. "
                f"WhatsApp: {total_wa} conversaciones. Anteriores a {limite:%Y-%m-%d}."
            )
            return

        web.delete()
        # Conversacion -> Mensaje en cascada
        Conversacion.objects.filter(pk__in=list(wa.values_list("pk", flat=True))).delete()
        self.stdout.write(
            f"Borrados {total_web} mensajes del chat web y {total_wa} conversaciones "
            f"de WhatsApp anteriores a {limite:%Y-%m-%d}."
        )
