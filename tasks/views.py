from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Task
from .serializers import TaskSerializer

class TaskListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = TaskSerializer

    def get_queryset(self):
        qs = Task.objects.all().order_by('-created_at')
        status_param = self.request.query_params.get('status')
        if status_param:
            # allow case-insensitive values: pending, completed, PENDING, COMPLETED
            status_param = status_param.strip().upper()
            if status_param in {Task.PENDING, Task.COMPLETED}:
                qs = qs.filter(status=status_param)
        return qs

class TaskRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

@api_view(['POST'])
def mark_task_completed(request, pk):
    """
    Mark a task as COMPLETED.
    POST /api/tasks/{pk}/complete/
    """
    task = get_object_or_404(Task, pk=pk)
    if task.status == Task.COMPLETED:
        return Response({"detail": "Task already completed."}, status=status.HTTP_200_OK)
    task.status = Task.COMPLETED
    task.save()
    serializer = TaskSerializer(task)
    return Response(serializer.data, status=status.HTTP_200_OK)
