from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Notification

User = get_user_model()


class NotificationTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="notif_user@example.com",
            password="StrongPassword123!",
            first_name="Ada",
            last_name="Lovelace",
        )
        self.n1 = Notification.objects.create(
            user=self.user, title="N1", message="First"
        )
        self.n2 = Notification.objects.create(
            user=self.user, title="N2", message="Second"
        )

    def test_list_unread_and_mark_all_read(self):
        self.client.force_authenticate(user=self.user)
        list_url = reverse("notifications:notification-list")

        res = self.client.get(list_url, {"unread": "true"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 2)

        mark_all = self.client.post(reverse("notifications:notification-mark-all-read"))
        self.assertEqual(mark_all.status_code, status.HTTP_200_OK)
        self.assertEqual(mark_all.data["marked_read"], 2)

        after = self.client.get(list_url, {"unread": "true"})
        self.assertEqual(after.data["count"], 0)
