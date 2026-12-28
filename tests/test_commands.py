"""No live computer input or outgoing network calls."""
import os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
tmp=tempfile.TemporaryDirectory()
os.environ["LOCALAPPDATA"]=tmp.name
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app"))
import desktop as d,player,intent,keymap,daily,connection as c,core

class Commands(unittest.TestCase):
    def test_new_tasks(self):
        import tasks,threading
        for text in ('Open Google and search for C++ & Qt','open chrome then search C++ & Qt','Google C++ & Qt'):
            self.assertEqual(tasks.search_command(text),'https://www.google.com/search?q=C%2B%2B+%26+Qt')
        self.assertIsNone(tasks.search_command('type google cats'))
        self.assertEqual(tasks.sequence('open notepad and type hello'),[('launch','notepad'),('type','hello')])
        self.assertEqual(tasks.sequence('scroll down twice'),[('scroll','down')]*2)
        self.assertEqual(d.parse('maximize this window'),('layout','maximize'))
        self.assertEqual(d.parse('snap window left'),('key','win left'))
        with self.assertRaises(ValueError):tasks.sequence('press delete then press enter')
        with patch.object(tasks.os,'startfile') as launch:
            event=threading.Event()
            with self.assertRaises(ValueError):tasks.route('open google and search for rain',True,False,event)
            launch.assert_not_called()
            tasks.route('open google and search for rain',True,True,event)
            launch.assert_called_once_with('https://www.google.com/search?q=rain')
        with patch.object(d,'prepare',return_value=d.Ticket('scroll','down',1,())),patch.object(d,'execute',return_value='Done.') as action,patch.object(d.gui,'GetForegroundWindow',return_value=1):
            tasks.route('scroll down twice',True,False,event)
            self.assertEqual(action.call_count,2)
        with patch.object(d,'prepare',return_value=d.Ticket('scroll','down',1,())),patch.object(d,'execute',return_value='Done.') as action,patch.object(d.gui,'GetForegroundWindow',return_value=2):
            with self.assertRaises(ValueError):tasks.route('scroll down twice',True,False,event)
            self.assertEqual(action.call_count,1)
    def test_intents(self):
        for prompt in ("whether in Giza","weathering Giza"):
            self.assertEqual(daily.parse(intent.fix(prompt))[:2],('weather','giza'))
        self.assertEqual(intent.fix("type Whether in Giza"),"type Whether in Giza")
        self.assertEqual(intent.rate_intent('common conversion rates today'),('rates','EGP'))
        self.assertEqual(intent.address('Done, sir.'),'Done, sir.')
        self.assertEqual(core.calc('2 * (5 + 1)'),'12')
    def test_player(self):
        for prompt in ("Skip add","skip ad in YouTube","skip out on youtube","click skip","skip this ad"):
            self.assertEqual(d.parse(prompt),('player','skip'))
        for name in ("Skip","Skip Ad","تخطي الإعلان"):
            self.assertEqual(player.button_type(name),"skip")
        for name in ("Skip navigation","Skip in 5","Visit advertiser"):
            self.assertIsNone(player.button_type(name))
        self.assertTrue(player.valid_url("https://www.youtube.com/watch?v=example"))
        self.assertFalse(player.valid_url("https://youtube.com.example.org/watch"))
    def test_controls(self):
        for key,code in keymap.mapping.items():self.assertEqual(keymap.codes(key),[code])
        def instant(k,v,label=''):
            return d.instant(d.Ticket(k,v,1,(1,'chrome.exe','Video'),field=(1,'DocumentControl',None,(),''),target=('ButtonControl',label,())))
        for key in ('space','ctrl tab','ctrl c','f11','left'):self.assertTrue(instant('key',key))
        for key in ('delete','enter','alt f4','ctrl w','ctrl v'):self.assertFalse(instant('key',key))
        self.assertTrue(instant('click','Settings','Settings'))
        self.assertFalse(instant('click','all','Delete all'))
        self.assertFalse(instant('click','Send','Send'))
    def test_connection(self):
        for url in ("https://example.org/v1","http://192.168.0.1:1234","http://127.0.0.1:1234/v1/other"):
            with self.assertRaises(ValueError):c.endpoint(url)
        self.assertEqual(c.endpoint("http://localhost:11434"),"http://127.0.0.1:11434/v1")
        with patch.object(c,"list_ids",return_value=["chat-small","chat-large"]):
            c.check(dict(model="chat-large"))
            with self.assertRaises(ValueError):c.check(dict(model="other"))
if __name__=='__main__':unittest.main()

