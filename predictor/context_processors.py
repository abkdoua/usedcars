from django.db.models import Q
from .models import Message


def unread_message_count(request):
    """Expose the signed-in user's total unread marketplace message count."""
    if not request.user.is_authenticated:
        return {'unread_message_count': 0}

    count = Message.objects.filter(
        conversation__buyer=request.user,
        read_at__isnull=True,
    ).exclude(sender=request.user).count()
    count += Message.objects.filter(
        conversation__seller=request.user,
        read_at__isnull=True,
    ).exclude(sender=request.user).count()
    return {'unread_message_count': count}
