from django.db import migrations, models
import uuid


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='ConnectIPSConfig',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('api_url', models.URLField(max_length=255)),
                ('merchant_id', models.CharField(max_length=100)),
                ('merchant_secret', models.CharField(max_length=255)),
                ('is_active', models.BooleanField(default=True)),
                ('timeout_seconds', models.IntegerField(default=30)),
            ],
            options={
                'db_table': 'connectips_config',
                'managed': True,
            },
        ),
        migrations.CreateModel(
            name='ConnectIPSTransaction',
            fields=[
                ('id', models.AutoField(primary_key=True, serialize=False)),
                ('uuid', models.CharField(db_index=True, default=uuid.uuid4, max_length=36, unique=True)),
                ('claim_uuid', models.CharField(db_index=True, max_length=36)),
                ('claim_code', models.CharField(db_index=True, max_length=50)),
                ('health_facility_id', models.IntegerField(blank=True, null=True)),
                ('health_facility_code', models.CharField(max_length=50)),
                ('health_facility_name', models.CharField(max_length=255)),
                ('insuree_id', models.IntegerField(blank=True, null=True)),
                ('insuree_chf_id', models.CharField(max_length=50)),
                ('insuree_name', models.CharField(max_length=255)),
                ('amount', models.DecimalField(decimal_places=2, max_digits=18)),
                ('currency', models.CharField(default='NPR', max_length=3)),
                ('connectips_transaction_id', models.CharField(blank=True, max_length=100, null=True)),
                ('connectips_status', models.CharField(blank=True, max_length=50, null=True)),
                ('connectips_response_code', models.CharField(blank=True, max_length=20, null=True)),
                ('connectips_response_message', models.TextField(blank=True, null=True)),
                ('connectips_response_raw', models.JSONField(blank=True, null=True)),
                ('status', models.CharField(
                    choices=[
                        ('PENDING', 'Pending'),
                        ('PROCESSING', 'Processing'),
                        ('SUCCESS', 'Success'),
                        ('FAILED', 'Failed'),
                        ('TIMEOUT', 'Timeout'),
                        ('CANCELLED', 'Cancelled'),
                    ],
                    db_index=True,
                    default='PENDING',
                    max_length=20,
                )),
                ('error_message', models.TextField(blank=True, null=True)),
                ('retry_count', models.IntegerField(default=0)),
                ('max_retries', models.IntegerField(default=3)),
                ('request_timestamp', models.DateTimeField(auto_now_add=True)),
                ('response_timestamp', models.DateTimeField(blank=True, null=True)),
                ('last_retry_timestamp', models.DateTimeField(blank=True, null=True)),
                ('audit_user_id', models.IntegerField(default=0)),
            ],
            options={
                'db_table': 'connectips_transaction',
                'managed': True,
                'ordering': ['-request_timestamp'],
            },
        ),
    ]
