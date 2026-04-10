from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("portfolio", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="daientry",
            name="kind",
            field=models.CharField(
                choices=[
                    ("decision", "Decisao"),
                    ("action", "Acao"),
                    ("impediment", "Impedimento"),
                ],
                max_length=20,
            ),
        ),
    ]
