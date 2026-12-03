import requests
from django.core.management.base import BaseCommand
from django.conf import settings
from core.models import Resena, ResenasConfig


class Command(BaseCommand):
    help = "Sincroniza reseñas de Google Places con la base de datos local (ejecutar semanalmente vía cron)"

    def handle(self, *args, **options):
        url = f"https://places.googleapis.com/v1/places/{settings.GOOGLE_PLACE_ID}"
        headers = {
            "X-Goog-Api-Key": settings.GOOGLE_PLACES_API_KEY,
            "X-Goog-FieldMask": "rating,userRatingCount,reviews",
        }
        params = {"languageCode": "es"}

        try:
            r = requests.get(url, headers=headers, params=params, timeout=10)
            r.raise_for_status()
            data = r.json()
        except Exception as e:
            self.stderr.write(self.style.ERROR(f"Error llamando a Places API: {e}"))
            return

        # --- Actualizar rating/total globales ---
        config = ResenasConfig.get_config()
        config.rating = data.get("rating", config.rating)
        config.total = data.get("userRatingCount", config.total)
        config.save()

        # --- Actualizar reseñas individuales ---
        google_reviews = [
            rev for rev in data.get("reviews", [])
            if rev.get("text", {}).get("text")
        ]

        creadas, actualizadas, borradas = 0, 0, 0

        for i, rev in enumerate(google_reviews):
            autor = rev.get("authorAttribution", {}).get("displayName", "")
            # Con languageCode=es, "text" llega traducido al español cuando la reseña
            # está en otro idioma. Guardamos el texto original (el que escribió el
            # cliente) y usamos "text" solo si Google no envía "originalText".
            texto = (
                rev.get("originalText", {}).get("text")
                or rev.get("text", {}).get("text", "")
            )
            rating = rev.get("rating", 5)
            foto_url = rev.get("authorAttribution", {}).get("photoUri", "")
            fecha_relativa = rev.get("relativePublishTimeDescription", "")

            # Clave estable: un autor tiene una sola reseña por lugar en Google.
            # Antes la clave incluía el texto, y si Google devolvía el mismo texto
            # en otro idioma se creaba una fila duplicada.
            existentes = list(Resena.objects.filter(autor=autor).order_by("-id"))
            if existentes:
                obj = existentes[0]
                for duplicada in existentes[1:]:
                    duplicada.delete()
                    borradas += 1
                obj.texto = texto
                obj.rating = rating
                obj.foto_url = foto_url
                obj.fecha_relativa = fecha_relativa
                obj.orden = i
                obj.save()
                actualizadas += 1
            else:
                Resena.objects.create(
                    autor=autor,
                    texto=texto,
                    rating=rating,
                    foto_url=foto_url,
                    fecha_relativa=fecha_relativa,
                    orden=i,
                )
                creadas += 1

        self.stdout.write(self.style.SUCCESS(
            f"Sync completada: {creadas} reseñas nuevas, {actualizadas} actualizadas, "
            f"{borradas} duplicadas eliminadas. "
            f"Rating: {config.rating}/5 ({config.total} totales)."
        ))