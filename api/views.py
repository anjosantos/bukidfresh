from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from django.http import HttpResponse
from django.template import loader


@api_view()
def null_view(request):
    return Response(status=status.HTTP_400_BAD_REQUEST)


@api_view()
def complete_view(request):
    template = loader.get_template('confirm/index.html')
    context = {}
    return HttpResponse(template.render(context, request))
