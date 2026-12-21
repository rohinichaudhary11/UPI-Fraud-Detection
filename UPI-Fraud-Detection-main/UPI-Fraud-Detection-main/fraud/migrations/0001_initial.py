from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [migrations.CreateModel(
        name="TransactionAnalysis",
        fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("session_key", models.CharField(db_index=True, max_length=40)),
            ("transaction_type", models.CharField(max_length=8)),
            ("amount", models.DecimalField(decimal_places=2, max_digits=16)),
            ("is_fraud", models.BooleanField()),
            ("probability", models.FloatField()),
            ("rule_flagged", models.BooleanField(default=False)),
            ("rule_reason", models.CharField(blank=True, max_length=160)),
            ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
        ],
        options={"ordering": ["-created_at"], "verbose_name_plural": "transaction analyses"},
    )]
