from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from needs.models import AidNeed, Notification


def make_need(reporter, **kw):
    defaults = dict(
        title='Well broken', description='Pump out', category='water',
        urgency='critical', status='verified', latitude=48.137, longitude=11.575,
    )
    defaults.update(kw)
    return AidNeed.objects.create(reporter=reporter, **defaults)


class BaseCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.reporter = User.objects.create_user('reporter', password='pass1234!')
        self.volunteer = User.objects.create_user('volunteer', password='pass1234!')
        self.moderator = User.objects.create_user('mod', password='pass1234!')
        self.moderator.profile.is_moderator = True
        self.moderator.profile.save()
        self.need = make_need(self.reporter)


class NotificationTest(BaseCase):
    def test_submit_notifies_reporter(self):
        self.client.force_authenticate(user=self.reporter)
        r = self.client.post('/api/needs/', {
            'title': 'T', 'description': 'D', 'category': 'food',
            'latitude': 1, 'longitude': 2,
        }, format='json')
        self.assertEqual(r.status_code, 201)
        self.assertTrue(Notification.objects.filter(
            recipient=self.reporter, message__icontains='waiting for moderation').exists())

    def test_approve_notifies_reporter(self):
        pending = make_need(self.reporter, status='pending_review', title='P')
        self.client.force_authenticate(user=self.moderator)
        self.client.post(f'/api/needs/{pending.pk}/approve/')
        self.assertTrue(Notification.objects.filter(
            recipient=self.reporter, message__icontains='approved').exists())

    def test_reject_notifies_reporter_with_reason(self):
        pending = make_need(self.reporter, status='pending_review', title='P')
        self.client.force_authenticate(user=self.moderator)
        self.client.post(f'/api/needs/{pending.pk}/reject/', {'reason': 'Duplicate'}, format='json')
        self.assertTrue(Notification.objects.filter(
            recipient=self.reporter, message__icontains='Duplicate').exists())

    def test_offer_notifies_reporter_not_volunteer(self):
        self.client.force_authenticate(user=self.volunteer)
        self.client.post(f'/api/needs/{self.need.pk}/commit/',
                         {'contributions': 'Time', 'contact': 'x'}, format='json')
        self.assertEqual(Notification.objects.filter(recipient=self.reporter).count(), 1)
        self.assertEqual(Notification.objects.filter(recipient=self.volunteer).count(), 0)

    def test_list_and_mark_read_only_own(self):
        Notification.objects.create(recipient=self.reporter, message='a')
        Notification.objects.create(recipient=self.volunteer, message='b')
        self.client.force_authenticate(user=self.reporter)
        data = self.client.get('/api/notifications/').json()
        self.assertEqual(data['unread'], 1)
        self.assertEqual(len(data['results']), 1)
        self.client.post('/api/notifications/read/')
        self.assertEqual(self.client.get('/api/notifications/').json()['unread'], 0)
        self.assertEqual(Notification.objects.filter(recipient=self.volunteer, is_read=False).count(), 1)


class FlagTest(BaseCase):
    def test_volunteer_can_flag(self):
        self.client.force_authenticate(user=self.volunteer)
        r = self.client.post(f'/api/needs/{self.need.pk}/flag/', {'reason': 'Spam'}, format='json')
        self.assertEqual(r.status_code, 201)
        self.need.refresh_from_db()
        self.assertTrue(self.need.is_flagged)

    def test_flag_requires_reason(self):
        self.client.force_authenticate(user=self.volunteer)
        r = self.client.post(f'/api/needs/{self.need.pk}/flag/', {}, format='json')
        self.assertEqual(r.status_code, 400)

    def test_cannot_flag_own_need(self):
        self.client.force_authenticate(user=self.reporter)
        r = self.client.post(f'/api/needs/{self.need.pk}/flag/', {'reason': 'x'}, format='json')
        self.assertEqual(r.status_code, 403)

    def test_cannot_flag_twice(self):
        self.client.force_authenticate(user=self.volunteer)
        self.client.post(f'/api/needs/{self.need.pk}/flag/', {'reason': 'x'}, format='json')
        r = self.client.post(f'/api/needs/{self.need.pk}/flag/', {'reason': 'x'}, format='json')
        self.assertEqual(r.status_code, 400)


class NeedDetailTest(BaseCase):
    def test_detail_returns_title_description_and_flag(self):
        self.need.is_flagged = True
        self.need.save()
        self.client.force_authenticate(user=self.volunteer)
        r = self.client.get(f'/api/needs/{self.need.pk}/')
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body['title'], 'Well broken')
        self.assertTrue(body['is_flagged'])
        self.assertNotIn('contact', body)

    def test_pending_need_detail_is_404(self):
        pending = make_need(self.reporter, status='pending_review')
        self.client.force_authenticate(user=self.volunteer)
        self.assertEqual(self.client.get(f'/api/needs/{pending.pk}/').status_code, 404)


class DistanceFilterTest(BaseCase):
    def test_radius_filters_by_distance(self):
        make_need(self.reporter, title='Far', latitude=52.52, longitude=13.405)  # Berlin ~500km
        self.client.force_authenticate(user=self.volunteer)
        r = self.client.get('/api/needs/map/', {'lat': 48.137, 'lng': 11.575, 'radius_km': 50})
        self.assertEqual([n['title'] for n in r.json()], ['Well broken'])
        r = self.client.get('/api/needs/map/', {'lat': 48.137, 'lng': 11.575, 'radius_km': 1000})
        self.assertEqual(len(r.json()), 2)

    def test_invalid_numbers_return_400(self):
        self.client.force_authenticate(user=self.volunteer)
        r = self.client.get('/api/needs/map/', {'lat': 'x', 'lng': '1', 'radius_km': '5'})
        self.assertEqual(r.status_code, 400)


class MyCommitmentsTest(BaseCase):
    def test_lists_only_own_offers_with_need_title(self):
        self.client.force_authenticate(user=self.volunteer)
        self.client.post(f'/api/needs/{self.need.pk}/commit/',
                         {'contributions': 'Time', 'contact': 'x'}, format='json')
        data = self.client.get('/api/commitments/my/').json()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['need_title'], 'Well broken')
        self.client.force_authenticate(user=self.reporter)
        self.assertEqual(self.client.get('/api/commitments/my/').json(), [])
