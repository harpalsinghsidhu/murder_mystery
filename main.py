import random
from kivy.app import App
from kivy.core.window import Window 
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button 
from kivy.uix.gridlayout import GridLayout 
from kivy.uix.label import Label 
from kivy.uix.popup import Popup 
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner 
from kivy.uix.togglebutton import ToggleButton

Window.clearcolor = (0.04, 0.04, 0.05, 1)
GOLD = (0.83, 0.69, 0.22, 1)
RED = (0.62, 0.08, 0.1, 1)
PANEL = (0.11, 0.11, 0.13, 1)
GREY = (0.4, 0.4, 0.4, 1)
TEXT = (0.9, 0.9, 0.9, 1)

SUSPECTS = ["Lady Rose", "Butler James", "Dr. Gray", "Chef Marco", "Miss Ivy"]
WEAPONS = ["Candlestick", "Knife", "Rope", "Poison", "Wrench"]
ROOMS = ["Library", "Kitchen", "Garden", "Cellar"]
ACTIONS = 8


def btn(text, color=PANEL, cb=None, cls=Button, **kw):
    b = cls(text=text, background_normal='', background_down='',
            background_color=color, color=GOLD, **kw)
    if cb:
        b.bind(on_release=cb)
    return b
    
    
class Case:
    def __init__(self):
        self.n = random.randint(100, 999)
        self.killer = random.choice(SUSPECTS)
        self.weapon = random.choice(WEAPONS)
        self.room = random.choice(ROOMS)
        others = [r for r in ROOMS if r != self.room]
        self.where = {s: self.room if s == self.killer else random.choice(others)
                      for s in SUSPECTS}
        self.left = ACTIONS
        
    def search(self, room):
        if room == self.room:
            return "Signs of a struggle! You find the %s hidden here." % self.weapon
        return "Nothing unusual here."
        
    def statement(self, s):
        people = [p for p in SUSPECTS if p != s]
        if s == self.killer:  # the killer lies about everything
            lie = random.choice([r for r in ROOMS if r != self.room])
            t = random.choice(people)
            wrong = random.choice([r for r in ROOMS if r != self.where[t]])
            return "I was in the %s. I saw %s in the %s." % (lie, t, wrong)
        t = self.killer if random.random() < 0.5 else random.choice(people)
        return "I was in the %s. I saw %s in the %s." % (
            self.where[s], t, self.where[t])
            
            
class MurderMystery(App):
    def build(self):
        self.title = "Who Did It?"
        root = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))
        self.head = Label(size_hint_y=None, height=dp(40), color=GOLD,
                          font_size='19sp', bold=True)
        root.add_widget(self.head)
        root.add_widget(self.section("ROOMS - tap to search"))
        g = GridLayout(cols=2, size_hint_y=None, height=dp(110), spacing=dp(6))
        for r in ROOMS:
            g.add_widget(btn(r, cb=lambda b, r=r: self.spend(
                "Searched the " + r, self.c.search(r))))
        root.add_widget(g)
        root.add_widget(self.section("SUSPECTS - tap to question"))
        self.sg = GridLayout(cols=2, size_hint_y=None, height=dp(170),
                             spacing=dp(6))
        root.add_widget(self.sg)
        self.msg = Label(color=TEXT, halign='left', valign='top')
        self.msg.bind(size=lambda l, s: setattr(l, 'text_size', (s[0], s[1])))
        root.add_widget(self.msg)
        row = BoxLayout(size_hint_y=None, height=dp(56), spacing=dp(8))
        row.add_widget(btn("NOTEBOOK", cb=self.notebook))
        self.ab = btn("ACCUSE", RED, self.accuse)
        row.add_widget(self.ab)
        root.add_widget(row)
        self.new_case()
        return root
        
    def section(self, text):
        return Label(text=text, size_hint_y=None, height=dp(24), color=GREY,
                     font_size='13sp')
                     
    def new_case(self):
        self.c = Case()
        self.log, self.out, self.over = [], set(), False
        self.ab.text = "ACCUSE"
        self.msg.text = ("A body lies in the mansion.\n\nSearch rooms and "
                         "question suspects. You have %d actions. The killer "
                         "lies - watch for stories that don't match." % ACTIONS)
        self.refresh()
        
    def refresh(self):
        self.head.text = "CASE #%d      ACTIONS: %d" % (self.c.n, self.c.left)
        self.sg.clear_widgets()
        for s in SUSPECTS:
            b = btn(s, cb=lambda b, s=s: self.spend(
                s + " says", self.c.statement(s)))
            if s in self.out:
                b.color = GREY
            self.sg.add_widget(b)
            
    def spend(self, label, text):
        if self.over:
            return 
        if self.c.left <= 0:
            self.msg.text = "No actions left. Time to ACCUSE!"
            return 
        self.c.left -= 1
        self.log.append("%s: %s" % (label, text))
        self.msg.text = "%s\n\n%s" % (label, text)
        if self.c.left == 0:
            self.msg.text += "\n\nNo actions left. Time to ACCUSE!"
        self.refresh()
        
    def notebook(self, *a):
        box = BoxLayout(orientation='vertical', spacing=dp(6), padding=dp(8))
        box.add_widget(self.section("Tap a name to rule out"))
        row = GridLayout(cols=3, size_hint_y=None, height=dp(100), spacing=dp(4))
        for s in SUSPECTS:
            t = btn(s, RED if s in self.out else PANEL, cls=ToggleButton,
                    state='down' if s in self.out else 'normal')
            t.bind(state=lambda b, st, s=s: self.mark(b, st, s))
            row.add_widget(t)
        box.add_widget(row)
        sv = ScrollView()
        lb = Label(text="\n\n".join(self.log) or "No clues yet.", color=TEXT,
                   size_hint_y=None, halign='left', valign='top')
        lb.bind(width=lambda l, w: setattr(l, 'text_size', (w, None)),
                texture_size=lambda l, s: setattr(l, 'height', s[1]))
        sv.add_widget(lb)
        box.add_widget(sv)
        p = Popup(title="Notebook", content=box, title_color=GOLD,
                  separator_color=GOLD, background_color=(0.05, 0.05, 0.06, 1))
        box.add_widget(btn("CLOSE", cb=lambda b: p.dismiss(),
                           size_hint_y=None, height=dp(48)))
        p.open()
        
    def mark(self, b, st, s):
        (self.out.add if st == 'down' else self.out.discard)(s)
        b.background_color = RED if st == 'down' else PANEL
        self.refresh()
        
    def accuse(self, *a):
        if self.over:
            return self.new_case()
        box = BoxLayout(orientation='vertical', spacing=dp(8), padding=dp(10))
        sp = []
        for t, v in (("Suspect?", SUSPECTS), ("Weapon?", WEAPONS),
                     ("Room?", ROOMS)):
            s = Spinner(text=t, values=v, background_normal='',
                        background_color=PANEL, color=GOLD)
            sp.append(s)
            box.add_widget(s)
        p = Popup(title="Make your accusation", content=box, title_color=GOLD,
                  separator_color=GOLD, size_hint=(0.9, 0.6),
                  background_color=(0.05, 0.05, 0.06, 1))
        box.add_widget(btn("ACCUSE!", RED, lambda b: self.verdict(p, sp)))
        p.open()
        
    def verdict(self, p, sp):
        g = [s.text for s  in sp]
        if g[0] not in SUSPECTS or g[1] not in WEAPONS or g[2] not in ROOMS:
            return 
        p.dismiss()
        c = self.c
        ok = g == [c.killer, c.weapon, c.room]
        self.over = True
        self.ab.text = "NEW CASE"
        self.msg.text = "%s\n\nIt was %s, with the %s, in the %s." % (
            "CASE SOLVED!" if ok else "WRONG! The killer got away.",
            c.killer, c.weapon, c.room)
            
            
MurderMystery().run()

