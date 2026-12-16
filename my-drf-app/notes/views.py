from django.shortcuts import render

from rest_framework import generics
from .models import Note
from .serializers import NoteSerializer

# GET (all notes) & POST (create note)
class NoteListCreateView(generics.ListCreateAPIView):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer

# GET (single), PUT/PATCH (update), DELETE (delete)
class NoteDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer