import json
from datetime import date
from types import SimpleNamespace

from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .content import parse_date, period, read_intro
from .models import About, Experience, Intro, Skill
from .richtext import clean, group_items, parse_lines


class RichTextTests(SimpleTestCase):
    def test_typed_bullets_become_nested_lists(self):
        html = "<p>• <u>Cloud:</u><br>&nbsp; • Dell:<br>&nbsp; &nbsp; • Unity<br>&nbsp; • NetApp</p>"
        self.assertEqual(clean(html), "<h4>Cloud</h4><ul><li>Dell:<ul><li>Unity</li></ul></li><li>NetApp</li></ul>")

    def test_real_lists_are_kept(self):
        self.assertEqual(clean("<p>Tools:</p><ul><li>Git</li></ul>"), "<h4>Tools</h4><ul><li>Git</li></ul>")

    def test_only_safe_markup_survives(self):
        html = '<p onclick="x()">A &lt;b&gt; <a href="javascript:x()">bad</a> <a href="https://a.ca">good</a></p>'
        self.assertEqual(clean(html), '<p>A &lt;b&gt; bad <a href="https://a.ca">good</a></p>')

    def test_empty_text(self):
        self.assertEqual(clean(""), "")

    def test_items_are_grouped_under_their_heading(self):
        lines = parse_lines("<p>• CI/CD<br>&nbsp; • GitLab • Azure DevOps</p><p>• Hosts<br>&nbsp; • Xen</p>")
        self.assertEqual(
            group_items(lines),
            [{"name": "CI/CD", "items": ["GitLab", "Azure DevOps"]}, {"name": "Hosts", "items": ["Xen"]}],
        )


class ContentTests(SimpleTestCase):
    def test_dates(self):
        self.assertEqual(parse_date("2022-02-01"), (date(2022, 2, 1), "Feb 2022"))
        self.assertEqual(parse_date("2014"), (date(2014, 1, 1), "2014"))
        self.assertEqual(parse_date("Present"), (date.today(), "Present"))

    def test_length_of_a_job(self):
        def length(start, end):
            return period(SimpleNamespace(start_date=start, end_date=end))["length"]

        self.assertEqual(length("2020-04-01", "2022-05-01"), "2 years 1 month")
        self.assertEqual(length("2014", "2019"), "5 years")
        self.assertEqual(length("2020-04-01", "2020-04-01"), "")

    def test_facts_are_taken_out_of_the_intro(self):
        facts, text = read_intro("<p>Location: Montreal<br>About me:</p><p>I build things.</p>")
        self.assertEqual(facts, [{"label": "Location", "value": "Montreal", "link": ""}])
        self.assertEqual([line.text for line in text], ["I build things."])


class PageTests(TestCase):
    def test_empty_site(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_scripts_from_other_places_are_refused(self):
        policy = self.client.get("/")["Content-Security-Policy"]
        self.assertIn("default-src 'self'", policy)
        self.assertIn("frame-ancestors 'none'", policy)

    def test_content_is_shown(self):
        Intro.objects.create(title="ADA LOVELACE", text="Engineer", content="<p>Hello</p>")
        Skill.objects.create(content="<p>• Cloud<br>&nbsp; • Azure</p>")
        Experience.objects.create(title="Acme", job_title="Admin", start_date="2020-01-01", end_date="Present")
        About.objects.create(content="<p>Made with Django</p>")
        page = self.client.get("/")
        for text in ("Ada Lovelace", "Engineer", "Azure", "Acme", "Jan 2020", "Made with Django"):
            self.assertContains(page, text)


class AdminTests(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_superuser("admin"))
        self.old = Experience.objects.create(title="Old", position=20)
        self.new = Experience.objects.create(title="New", position=10)
        self.order_url = reverse("admin:resume_experience_order")

    def save_order(self, *ids):
        return self.client.post(self.order_url, json.dumps(ids), content_type="application/json")

    def test_every_screen_opens(self):
        Intro.objects.create(title="Ada")
        for name in (
            "index",
            "resume_experience_changelist",
            "resume_experience_add",
            "resume_skillicon_add",
        ):
            self.assertEqual(self.client.get(reverse(f"admin:{name}")).status_code, 200, name)
        self.assertRedirects(self.client.get(reverse("admin:resume_intro_changelist")), "/admin/resume/intro/1/change/")

    def test_new_job_goes_first(self):
        fields = {"title": "Newest", "job_title": "a", "sub_title": "b", "content": "<p>c</p>"}
        self.client.post(
            reverse("admin:resume_experience_add"), {**fields, "start_date": "2026", "end_date": "Present"}
        )
        self.assertEqual(Experience.objects.first().title, "Newest")

    def test_order_is_saved(self):
        self.assertEqual(self.save_order(self.old.pk, self.new.pk).status_code, 200)
        self.assertEqual(list(Experience.objects.all()), [self.old, self.new])

    def test_outdated_order_is_refused(self):
        self.assertEqual(self.save_order(self.old.pk).status_code, 409)
        self.assertEqual(list(Experience.objects.all()), [self.new, self.old])

    def test_uploads_need_a_login(self):
        self.client.logout()
        self.assertEqual(self.client.post("/ckeditor5/image_upload/").status_code, 403)

    def test_order_needs_a_login(self):
        self.client.logout()
        self.assertEqual(self.save_order(self.old.pk, self.new.pk).status_code, 302)
