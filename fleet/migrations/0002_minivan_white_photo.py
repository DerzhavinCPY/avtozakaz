from django.db import migrations


OLD_PHOTO = "fleet/toyota-alphard.jpg"
NEW_PHOTO = "fleet/toyota-alphard-white.png"


def replace_photo(apps, schema_editor):
    car = apps.get_model("fleet", "Car")
    car.objects.using(schema_editor.connection.alias).filter(
        slug="toyota-alphard", photo_path=OLD_PHOTO,
    ).update(photo_path=NEW_PHOTO)


def restore_photo(apps, schema_editor):
    car = apps.get_model("fleet", "Car")
    car.objects.using(schema_editor.connection.alias).filter(
        slug="toyota-alphard", photo_path=NEW_PHOTO,
    ).update(photo_path=OLD_PHOTO)


class Migration(migrations.Migration):
    dependencies = [("fleet", "0001_initial")]
    operations = [migrations.RunPython(replace_photo, restore_photo)]
