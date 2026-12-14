import unittest
import xml.etree.ElementTree as ET
from apply_classic import transform, ITEMS, menu_name

FIXTURE = '<recovery><pages>' + ''.join(
    f'<page name="{name}"><action function="page">keep</action></page>'
    for name in ('main2', 'install', 'backup', 'restore', 'sideload', 'reboot', 'wipe')
) + '</pages></recovery>'

class ClassicTest(unittest.TestCase):
    def test_menu_is_navigation_only_and_wraps(self):
        pages = {p.get('name'): p for p in ET.fromstring(transform(FIXTURE)).findall('./pages/page')}
        for i, (_, dest) in enumerate(ITEMS):
            page = pages[menu_name(i)]
            self.assertFalse(page.findall('./button'))
            self.assertEqual(len(page.findall('./fill[@color="#145DA0"]')), 1)
            self.assertEqual({a.get('function') for a in page.findall('.//action[@function]')}, {'page', 'queueclear', 'set'})
            self.assertNotIn('wipe', [a.text for a in page.findall('.//action[@function]')])
            key = {a.find('touch').get('key'): a.find('.//action[@function="page"]').text for a in page.findall('./action') if a.find('touch').get('key')}
            self.assertEqual(key, {'volup': menu_name((i-1) % len(ITEMS)),
                                   'voldown': menu_name((i+1) % len(ITEMS)), 'power': dest})
        install = pages['main2'].find('./action/touch[@key="power"]/..')
        self.assertEqual([a.get('function') for a in install.findall('actions/action')], ['queueclear', 'set', 'page'])
        self.assertEqual([a.text for a in install.findall('actions/action')], [None, 'tw_selectimage=0', 'install'])
        self.assertIn('wipe', [a.text for a in pages['classic_advanced'].findall('.//action[@function="page"]')])
        self.assertIn('MOAI RECOVERY', ''.join(pages['main2'].itertext()))
        self.assertEqual(pages['wipe'].find('action').text, 'keep')
        self.assertIn('%tw_version%', ''.join(pages['classic_about'].itertext()))
        self.assertIsNotNone(pages['classic_log'].find('console'))

    def test_idempotent(self):
        a = transform(FIXTURE)
        self.assertEqual(transform(a), a)

    def test_reject_missing_dependencies(self):
        with self.assertRaises(ValueError):
            transform('<recovery><pages><page name="main2"/></pages></recovery>')

if __name__ == '__main__':
    unittest.main()
