from django.test import TestCase, override_settings
from .models import Project


@override_settings(ALLOWED_HOSTS=["testserver"])
class PortfolioTests(TestCase):
    def test_draft_visibility(self):
        item = Project.objects.create(title="Draft example", published=False)
        self.assertNotContains(self.client.get("/", secure=True), item.title)
        url = f"/projects/{item.slug}/"
        self.assertEqual(self.client.get(url, secure=True).status_code, 404)
        item.published = True
        item.save()
        self.assertContains(self.client.get(url, secure=True), item.title)

    def test_studio_requires_login(self):
        for path in ("/dashboard/", "/dashboard/preview/", "/dashboard/messages/"):
            response = self.client.get(path, secure=True)
            self.assertEqual(response.status_code, 302)
            self.assertTrue(response.url.startswith("/login/"))

    def test_unknown_media_is_private(self):
        response = self.client.get("/media/projects/unknown.jpg", secure=True)
        self.assertEqual(response.status_code, 404)
