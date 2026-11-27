"""Picture storage for the live site.

Vercel cannot keep uploaded files (each server's disk is read-only and temporary), so on
Vercel the product and slide pictures uploaded in the dashboard are saved in the database
(table store_storedfile) instead. Pictures that ship with the code in media/ are still found
there. On your computer Django keeps using the normal media/ folder.
"""
from django.conf import settings
from django.core.exceptions import SuspiciousFileOperation
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage, Storage
from django.utils.deconstruct import deconstructible


@deconstructible
class DatabaseStorage(Storage):
    def __init__(self):
        self.disk = FileSystemStorage()  # MEDIA_ROOT, read-only fallback for files in the repo

    @staticmethod
    def _model():
        from .models import StoredFile
        return StoredFile

    def _on_disk(self, name):
        try:
            return self.disk.exists(name)
        except SuspiciousFileOperation:
            return False

    def _save(self, name, content):
        content.seek(0)
        self._model().objects.create(name=name, content=content.read())
        return name

    def _open(self, name, mode="rb"):
        row = self._model().objects.filter(name=name).only("content").first()
        if row is not None:
            f = ContentFile(bytes(row.content), name=name)
            return f
        return self.disk.open(name, mode)

    def exists(self, name):
        return self._model().objects.filter(name=name).exists() or self._on_disk(name)

    def delete(self, name):
        self._model().objects.filter(name=name).delete()

    def size(self, name):
        row = self._model().objects.filter(name=name).values_list("size", flat=True).first()
        return row if row is not None else self.disk.size(name)

    def url(self, name):
        return settings.MEDIA_URL + name.replace("\\", "/")
