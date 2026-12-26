import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSfAITZkiQE--t7hHN9d2XzLwZrGyDJy0zrLsUDTYHz-ZHQ_1A/viewform'
STEP_2_FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSdvlsqXGj_7ldsrav6uWnSzOJlBXa5v4NCUNeGq__WYUeZEPg/viewform'

class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids = []
        self.hrefs = []
        self.words = []
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a: self.ids.append(a['id'])
        if tag == 'a': self.hrefs.append(a.get('href', ''))
    def handle_data(self, data): self.words.append(data)

class Spring27Tests(unittest.TestCase):
    def test_semester_menus_link_to_upcoming_spring_without_replacing_current_fall(self):
        for name in ('index.html', 'fall26.html', 'spring26.html', 'fall25.html',
                     'spring25.html', 'fall24.html', 'spring24.html', 'fall23.html', 'spring23.html'):
            source = (ROOT / name).read_text()
            nav = re.search(r'<nav id="nav-menu-container">[\s\S]*?</nav>', source)
            self.assertIsNotNone(nav, name)
            self.assertEqual(Page(nav.group()).hrefs.count('spring27.html'), 1, name)
            self.assertIn('Spring 2027 (upcoming)', nav.group(), name)
        index = (ROOT / 'index.html').read_text()
        self.assertIn('Explore Fall 2026', index)
        self.assertIn('Fall 2026 applications are closed', index)

    def test_admissions_encourages_step_1_now_and_step_2_later(self):
        source = (ROOT / 'spring27.html').read_text()
        section = re.search(r'<section id="admissions"[\s\S]*?</section>', source)
        self.assertIsNotNone(section)
        assert section is not None
        admissions = section.group()
        text = ' '.join(' '.join(Page(admissions).words).split())
        self.assertIn('as soon as possible', text)
        self.assertIn('updates and changes from the course team', text)
        self.assertIn('Do not wait to finish Step 2 before submitting Step 1.', text)
        self.assertEqual(admissions.count('class="studio-step-title"'), 2)
        self.assertIn('Step&nbsp;1', admissions)
        self.assertIn('Step&nbsp;2', admissions)
        self.assertIn('cross&#8209;registration', admissions)
        self.assertIn('takes more time and can be completed after Step 1', text)
        self.assertIn('by the deadline for your chosen application wave', text)
        self.assertIn('Both application forms (Steps 1 and 2) must be completed for review.', text)
        self.assertEqual(Page(admissions).hrefs, [FORM, STEP_2_FORM])

    def test_spring_course_team_matches_fall_and_format_is_described(self):
        source = (ROOT / 'spring27.html').read_text()
        self.assertIn('Course format:', source)
        self.assertNotIn('Teams receive mentor feedback', source)
        self.assertIn('<h2 style="color: #191919">Course Team</h2>', source)
        self.assertNotIn('Previous Course Team', source)
        self.assertIn('Spring 2027 mentors and speakers will be announced', source)
        index = (ROOT / 'index.html').read_text()
        self.assertIn('Explore Fall 2026', index)

    def test_upcoming_term_has_its_own_application_and_no_old_term_resources(self):
        path = ROOT / 'spring27.html'
        self.assertTrue(path.exists(), 'Spring 2027 needs a dedicated page')
        source = path.read_text()
        page = Page(source)
        text = ' '.join(' '.join(page.words).split())
        self.assertIn('AI Studio | Spring 2027', source)
        self.assertIn('Step 1', text)
        self.assertEqual([href for href in page.hrefs if 'docs.google.com/forms/' in href], [FORM, STEP_2_FORM])
        self.assertNotIn('Applications are not open yet', text)
        self.assertNotIn('1FAIpQLSda4gTkdJINbIhc_TLhQaGgtHSQwxC6pqAB6o55_FvcUc74dQ', source)
        self.assertIn('Step 2', text)
        self.assertIn('Step 2: NANDA Town Assessment', text)
        self.assertNotIn('when it is released', text)
        step_2 = re.search(r'<a\b[^>]*href="' + re.escape(STEP_2_FORM) + r'"[^>]*>(.*?)</a>', source)
        if step_2 is None:
            self.fail('Step 2 must link to the Spring 2027 responder form')
        self.assertIn('target="_blank"', step_2.group())
        self.assertIn('rel="noopener noreferrer"', step_2.group())
        for old in ['qD21EGUYxMnqYsN39', '1jFbnDjcxVRTKdza8', 'qecxvq7s', '/courses/40577', '1SyC6Yrxqn9DHvM7BHzRvkugPSR8811S6dczXJ754pf0']:
            self.assertNotIn(old, source)
        for date in ['September', 'August', 'November 19', 'December 3', 'December 10']:
            self.assertNotIn(date, text)
        self.assertNotIn('drive.google.com/drive/folders/', source)
        self.assertNotIn('docs.google.com/spreadsheets/', source)
        self.assertEqual(len(page.ids), len(set(page.ids)))
        for href in page.hrefs:
            if href.startswith('#') and len(href) > 1:
                self.assertIn(href[1:], page.ids)
        self.assertNotIn('\u2014', source)

if __name__ == '__main__': unittest.main()
