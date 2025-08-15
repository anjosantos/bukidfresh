import sys
from io import BytesIO

from PIL import Image

from django.core.files.uploadedfile import InMemoryUploadedFile


def optimize_image(image_field, basewidth=None):
    image = Image.open(image_field)
    outputIoStream = BytesIO()
    image_format = image.format
    field_class_name = 'ImageField'
    if hasattr(image_field, 'field'):
        field_class_name = image_field.field.__class__.__name__

    if basewidth:
        width_percent = basewidth/float(image.size[0])
        height_size = int(image.size[1] * width_percent)
        image = image.resize((basewidth, height_size), Image.ANTIALIAS)
    image_file = BytesIO()
    image.save(
        outputIoStream, image_format, quality=90, optimize=True
    )
    outputIoStream.seek(0)
    uploadedImage = InMemoryUploadedFile(
        outputIoStream, field_class_name,
        f"{image_field.name.split('.')[0]}.{image_format.lower()}",
        f'image/{image_format.lower()}', sys.getsizeof(outputIoStream),
        None
    )
    return uploadedImage
