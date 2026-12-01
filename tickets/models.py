from uuid import uuid4

from django.db.models import DateTimeField
from django.db.models import Model
from django.db.models import UUIDField


class BaseModel(Model):
    created_at = DateTimeField('Criado em', auto_now_add=True)

    updated_at = DateTimeField('Atualizado em', auto_now=True)

    uuid = UUIDField('UUID', default=uuid4, unique=True, editable=False)

    class Meta:
        abstract = True
