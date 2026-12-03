from django.db import models
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


class Project(models.Model):
    AREA_SOFTWARE = 'software'
    AREA_WEB = 'web'
    AREA_IA = 'ia'
    AREA_CHOICES = [
        (AREA_SOFTWARE, _("Software a medida")),
        (AREA_WEB, _("Webs, hosting y servidores")),
        (AREA_IA, _("IA y automatización")),
    ]

    title = models.CharField(max_length=200, verbose_name="Título")
    slug = models.SlugField(max_length=200, unique=True, blank=True, null=True, verbose_name="Slug")
    meta_description = models.CharField(max_length=160, blank=True, verbose_name="Meta descripción")
    description = CKEditor5Field(verbose_name="Descripción")
    image = models.ImageField(verbose_name="Imagen", upload_to="projects")
    link = models.URLField(verbose_name="Dirección WEB", null=True, blank=True)
    area = models.CharField(max_length=10, choices=AREA_CHOICES, blank=True, default='', verbose_name="Área")
    order = models.PositiveIntegerField(default=0, verbose_name="Orden")
    created = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de creación")
    updated = models.DateTimeField(auto_now=True, verbose_name="Fecha de edición")

    class Meta:
        verbose_name = "proyecto"
        verbose_name_plural = "proyectos"
        ordering = ["order", "-created"]

    def get_absolute_url(self):
        return reverse('portfolio:project_detail', kwargs={'slug': self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class ProjectTranslation(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='translations')
    language = models.CharField(max_length=5)
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, blank=True, verbose_name="Slug")
    meta_description = models.CharField(max_length=160, blank=True, verbose_name="Meta descripción")
    link = models.CharField(verbose_name="Dirección WEB", max_length=200, null=True, blank=True)
    description = CKEditor5Field(verbose_name="Descripción", blank=True, null=True)

    class Meta:
        unique_together = ('project', 'language')

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.project.title} ({self.language})'