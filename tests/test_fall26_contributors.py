import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    'Justin (Minggan) Wei', 'Wafaa Arbash', 'Vedh Krishnan',
    'Zafer Sahinoglu', 'Mihir Sarkar', 'Eduardo Baena', 'Thomas Olson',
    'Sandy Suh', 'Kate Meyer', 'Mike Boensel', 'Chris Pease', 'Abdou Sairi',
    'Nidhi Bali', 'Mats Terwiesch', 'Cole Leng', 'Johnson James',
    'Elsa Bismuth', 'Arvind Saraf', 'Nate Aune', 'Ty Perez',
    'Karthik Sreedhar', 'Mahesh Lambe', 'Santanu Bhattacharya',
    'Shubham Dubey', 'Jordan Louie', 'Navid Aghasadeghi', 'Rula Awad',
    'Hakan Sonmez', 'Taleb Alashkar', 'Dillon Johnson', 'David Stanley',
    'Jagrati Rathi', 'Abby Damodaran', 'Muhammad Bilal', 'Samuel Oh',
    'Michelle Winters', 'Xian Ke', 'Andrew Mead', 'Mana Dhillon',
}


class Contributors(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.names = []
        self.roles = []
        self.links = []
        self.cards = 0
        self.heading = False
        self.role = False
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'article' and attrs.get('class') == 'studio-contributor-card':
            self.cards += 1
        if tag == 'h4':
            self.heading = True
        if tag == 'p' and attrs.get('class') == 'studio-contributor-role':
            self.role = True
        if tag == 'a':
            self.links.append(attrs)

    def handle_data(self, data):
        if self.heading:
            self.names.append(data.strip())
        if self.role:
            self.roles.append(data.strip())

    def handle_endtag(self, tag):
        if tag == 'h4':
            self.heading = False
        if tag == 'p':
            self.role = False


class Fall26ContributorsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / 'fall26.html').read_text()
        cls.section = cls.source.split('id="mentors-and-speakers"', 1)[1].split('</section>', 1)[0]
        cls.people = Contributors(cls.section)

    def test_complete_deduplicated_roster(self):
        self.assertEqual(set(self.people.names), EXPECTED)
        self.assertEqual(len(self.people.names), 39)
        self.assertEqual(self.people.cards, 39)
        self.assertEqual(self.people.roles.count('Mentor'), 36)
        self.assertEqual(self.people.roles.count('Guest Speaker'), 2)
        self.assertEqual(self.people.roles.count('Mentor & Guest Speaker'), 1)
        for staff in ('Ramesh Raskar', 'Nikolay Vyahhi', 'Maria Gorskikh',
                      'Gabe Montague', 'Pradyumna Chari', 'Frido Haugg', 'John Werner'):
            self.assertNotIn(staff, self.people.names)

    def test_public_profiles_only_no_private_contact_or_booking_data(self):
        self.assertNotRegex(self.section, r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}')
        for private in ('mailto:', 'calendly.com', 'calendar.app.google',
                        'docs.google.com/spreadsheets/'):
            self.assertNotIn(private, self.section)
        for link in self.people.links:
            self.assertRegex(link['href'], r'^https://(?:www\.linkedin\.com/in/|luma\.com/3n1pe9l1$)')
            self.assertEqual(link.get('target'), '_blank')
            self.assertEqual(set(link.get('rel', '').split()), {'noopener', 'noreferrer'})
        self.assertNotIn('will be announced', self.section)
        self.assertNotIn('\u2014', self.section)

    def test_local_assets_and_responsive_scoped_styles(self):
        self.assertIn('style_s2025.css?v=20261202-mentors', self.source)
        css = (ROOT / 'assets/css/style_s2025.css').read_text()
        self.assertIn('.fall26-page .studio-contributors-grid', css)
        self.assertIn('grid-template-columns: repeat(3, minmax(0, 1fr))', css)
        self.assertIn('@media (max-width: 575px)', css)
        self.assertIn('.studio-contributor-card h4 a:focus-visible', css)
        for asset in re.findall(r'(?:src|href)="(assets/[^"?]+)', self.source):
            self.assertTrue((ROOT / asset).exists(), asset)


if __name__ == '__main__':
    unittest.main()
