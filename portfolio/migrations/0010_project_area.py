from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('portfolio', '0009_alter_project_options_project_order'),
    ]

    operations = [
        migrations.AddField(
            model_name='project',
            name='area',
            field=models.CharField(
                blank=True,
                choices=[
                    ('software', 'Software a medida'),
                    ('web', 'Webs, hosting y servidores'),
                    ('ia', 'IA y automatización'),
                ],
                default='',
                max_length=10,
                verbose_name='Área',
            ),
        ),
    ]
