from django.contrib.auth.decorators import permission_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from .models import Document

@permission_required('registry.view_document', raise_exception=True)
def download_document(request, pk):
    document = get_object_or_404(Document, pk=pk)
    try:
        file = document.file.open('rb')
    except FileNotFoundError:
        raise Http404('Файл не найден')
    return FileResponse(file, as_attachment=True, filename=document.name)
