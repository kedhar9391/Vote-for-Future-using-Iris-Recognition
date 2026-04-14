from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from users.models import Voter, Vote, State, City


class BasicViewTests(TestCase):
    """Test that public-facing pages return HTTP 200 and staff-only pages redirect non-staff."""

    def setUp(self):
        self.client = Client()
        # Regular voter
        self.voter_user = User.objects.create_user(username='regularvoter', password='voterpass123')
        # Staff / admin user
        self.staff_user = User.objects.create_user(username='staffadmin', password='staffpass123', is_staff=True)

    # --- Public pages (no login needed) ---
    def test_home(self):
        response = self.client.get(reverse("users-home"))
        self.assertEqual(response.status_code, 200)

    def test_signin_get(self):
        response = self.client.get(reverse("users_signin"))
        self.assertEqual(response.status_code, 200)

    def test_face_login_get(self):
        response = self.client.get(reverse("users_face"))
        self.assertEqual(response.status_code, 200)

    def test_iris_login_get(self):
        response = self.client.get(reverse("users_iris"))
        self.assertEqual(response.status_code, 200)

    def test_login_get(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)

    # --- Staff-only pages: unauthenticated → redirect (302) ---
    def test_voterslist_unauthenticated_redirects(self):
        response = self.client.get(reverse("voterslist"))
        self.assertEqual(response.status_code, 302)

    def test_register_unauthenticated_redirects(self):
        response = self.client.get(reverse("users-register"))
        self.assertEqual(response.status_code, 302)

    def test_register_face_unauthenticated_redirects(self):
        response = self.client.get(reverse("register_with_face"))
        self.assertEqual(response.status_code, 302)

    # --- Staff-only pages: regular voter → redirect to home (no permission) ---
    def test_voterslist_regular_voter_denied(self):
        self.client.login(username='regularvoter', password='voterpass123')
        response = self.client.get(reverse("voterslist"))
        self.assertEqual(response.status_code, 302)

    def test_register_regular_voter_denied(self):
        self.client.login(username='regularvoter', password='voterpass123')
        response = self.client.get(reverse("users-register"))
        self.assertEqual(response.status_code, 302)

    # --- Staff-only pages: staff user → allowed (200) ---
    def test_voterslist_staff_allowed(self):
        self.client.login(username='staffadmin', password='staffpass123')
        response = self.client.get(reverse("voterslist"))
        self.assertEqual(response.status_code, 200)

    def test_register_face_staff_allowed(self):
        self.client.login(username='staffadmin', password='staffpass123')
        response = self.client.get(reverse("register_with_face"))
        self.assertEqual(response.status_code, 200)


class VoterLoginFormTests(TestCase):
    """Test that the voter login form works correctly with votername/password."""

    def setUp(self):
        self.client = Client()
        # Create a real Django User that a voter would authenticate as
        self.user = User.objects.create_user(username='testvoter', password='testpass123')

    def test_valid_voter_login(self):
        """A valid votername + password should authenticate and redirect."""
        response = self.client.post(reverse("users_signin"), {
            'votername': 'testvoter',
            'password': 'testpass123',
        })
        # Should redirect to vote_casting on success (302)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('vote_casting'))

    def test_invalid_voter_login(self):
        """Wrong credentials should stay on sign-in page with error."""
        response = self.client.post(reverse("users_signin"), {
            'votername': 'testvoter',
            'password': 'wrongpassword',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid username or password')

    def test_empty_voter_login(self):
        """Empty form should re-render sign-in page with errors."""
        response = self.client.post(reverse("users_signin"), {})
        self.assertEqual(response.status_code, 200)


class CastVoteTests(TestCase):
    """Test that vote casting works correctly and does NOT delete votes."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='voter1', password='password123')

    def test_vote_requires_login(self):
        """Unauthenticated users should be redirected away from the vote page."""
        response = self.client.get(reverse("vote_casting"))
        # Our view redirects unauthenticated users to face login
        self.assertEqual(response.status_code, 302)

    def test_cast_vote_persists(self):
        """Casting a vote must create a Vote object and NOT delete other votes."""
        self.client.login(username='voter1', password='password123')

        # Pre-create a vote from another user to make sure it isn't deleted
        other_user = User.objects.create_user(username='voter2', password='password123')
        Vote.objects.create(party='Party A', user=other_user)
        initial_count = Vote.objects.count()
        self.assertEqual(initial_count, 1)

        # Cast this user's vote
        response = self.client.post(reverse("vote_casting"), {'party': 'Party B'})

        # Vote count should be 2, not reset to 1
        self.assertEqual(Vote.objects.count(), 2)
        # Should redirect after voting
        self.assertEqual(response.status_code, 302)

    def test_cannot_vote_twice(self):
        """A user who has already voted should NOT be allowed to vote again."""
        self.client.login(username='voter1', password='password123')
        Vote.objects.create(party='Party A', user=self.user)

        response = self.client.post(reverse("vote_casting"), {'party': 'Party B'})
        # Vote count should still be 1
        self.assertEqual(Vote.objects.count(), 1)
        # Should redirect home
        self.assertEqual(response.status_code, 302)


class VoterRegistrationTests(TestCase):
    """Test voter registration via the standard form (staff only)."""

    def setUp(self):
        self.client = Client()
        self.state = State.objects.create(name='TestState')
        self.city = City.objects.create(name='TestCity', state=self.state)
        # Only staff can register voters
        self.staff_user = User.objects.create_user(
            username='staffadmin', password='staffpass123', is_staff=True
        )
        self.client.login(username='staffadmin', password='staffpass123')

    def test_register_voter_creates_voter_and_user(self):
        """Staff submitting valid voter data should create a Voter + Django User."""
        response = self.client.post(reverse("users-register"), {
            'votername': 'newvoter',
            'email': 'voter@test.com',
            'age': 25,
            'gender': 'M',
            'state': 'TestState',
            'city': 'TestCity',
            'password': 'securepass123',
            'submit_choice': '',
            'voterid': '',
            'status': '',
        })
        self.assertTrue(Voter.objects.filter(votername='newvoter').exists())
        self.assertTrue(User.objects.filter(username='newvoter').exists())

    def test_register_duplicate_voter_rejected(self):
        """Registering a voter twice with the same name should fail."""
        Voter.objects.create(
            votername='dupvoter', email='a@a.com', age=25,
            gender='M', state='TestState', city='TestCity',
            voterid='ABC123', status='', password='pass', submit_choice='',
        )
        self.client.post(reverse("users-register"), {
            'votername': 'dupvoter',
            'email': 'b@b.com',
            'age': 30,
            'gender': 'F',
            'state': 'TestState',
            'city': 'TestCity',
            'password': 'anotherpass',
            'submit_choice': '',
            'voterid': '',
            'status': '',
        })
        # Only 1 voter should exist
        self.assertEqual(Voter.objects.filter(votername='dupvoter').count(), 1)


class RoleBasedAccessTests(TestCase):
    """Verify role-based access is properly enforced site-wide."""

    def setUp(self):
        self.client = Client()
        self.voter = User.objects.create_user(username='voter1', password='pass123')
        self.staff = User.objects.create_user(username='admin1', password='pass123', is_staff=True)

    def test_voter_redirected_from_voterslist(self):
        """A regular voter must NOT be able to see the voters list."""
        self.client.login(username='voter1', password='pass123')
        response = self.client.get(reverse('voterslist'))
        self.assertNotEqual(response.status_code, 200)

    def test_staff_can_access_voterslist(self):
        """Staff users must be able to access the voters list."""
        self.client.login(username='admin1', password='pass123')
        response = self.client.get(reverse('voterslist'))
        self.assertEqual(response.status_code, 200)

    def test_voter_redirect_after_login_goes_to_vote(self):
        """After logging in via voter_signin, a regular voter should land on vote_casting."""
        response = self.client.post(reverse('users_signin'), {
            'votername': 'voter1',
            'password': 'pass123',
        })
        self.assertRedirects(response, reverse('vote_casting'))

    def test_voter_cannot_access_register_iris(self):
        """A regular voter must NOT access the iris registration page."""
        self.client.login(username='voter1', password='pass123')
        response = self.client.get(reverse('register_with_iris'))
        self.assertNotEqual(response.status_code, 200)
