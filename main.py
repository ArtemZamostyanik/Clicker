from kivy.app import App
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.core.window import Window
from kivy.animation import Animation
from kivy.uix.image import Image
from kivy import platform
from kivy.properties import NumericProperty
from kivy.clock import Clock
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Menu(Screen):
    def go_game(self, *args):
        self.manager.current = "game"
        self.manager.transition.direction = "left"

    def go_settings(self, *args):
        self.manager.current = "settings"
        self.manager.transition.direction = "up"

    def exit_app(self, *args):
        App.get_running_app().stop()


class Settings(Screen):
    def go_menu(self, *args):
        self.manager.current = "menu"
        self.manager.transition.direction = "down"


class RotatedImage(Image):
    pass


class Diamond(RotatedImage):
    COEF_MULT = 1.5
    angle = NumericProperty(0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.anim_play = False
        self.interaction_block = True
        self.diamond_current = None
        self.diamond_index = 0
        self.hp_current = None
        self.GAME_SCREEN = None

    def on_kv_post(self, base_widget):
        self.GAME_SCREEN = self.parent.parent.parent
        return super().on_kv_post(base_widget)

    def new_diamond(self, *args):
        app = App.get_running_app()
        self.diamond_current = app.LEVELS[app.LEVEL][self.diamond_index]
        self.source = app.DIAMONDS[self.diamond_current]["source"]
        self.hp_current = app.DIAMONDS[self.diamond_current]["hp"]
        self.swim()

    def swim(self):
        self.pos = (self.GAME_SCREEN.x - self.width, self.GAME_SCREEN.height / 2)
        self.opacity = 1
        swim = Animation(x=self.GAME_SCREEN.width / 2 - self.width / 2, duration=1)
        swim.start(self)
        swim.bind(on_complete=lambda *_: setattr(self, "interaction_block", False))

    def defeated(self):
        self.interaction_block = True

        anim = Animation(angle=self.angle + 360, d=1, t="in_cubic")

        old_size = self.size[:]
        old_pos = self.pos[:]

        new_size = (self.size[0] * self.COEF_MULT * 3, self.size[1] * self.COEF_MULT * 3)
        new_pos = (
            self.pos[0] - (new_size[0] - self.size[0]) / 2,
            self.pos[1] - (new_size[1] - self.size[1]) / 2,
        )

        anim &= Animation(size=new_size) + Animation(size=old_size, duration=0)
        anim &= Animation(pos=new_pos) + Animation(pos=old_pos, duration=0)
        anim &= Animation(opacity=0)
        anim.start(self)

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos) or self.anim_play or self.interaction_block:
            return False

        self.hp_current -= 1
        self.GAME_SCREEN.score += 1

        if self.hp_current > 0:
            old_size = self.size[:]
            old_pos = self.pos[:]

            new_size = (self.size[0] * self.COEF_MULT, self.size[1] * self.COEF_MULT)
            new_pos = (
                self.pos[0] - (new_size[0] - self.size[0]) / 2,
                self.pos[1] - (new_size[1] - self.size[1]) / 2,
            )

            zoom = Animation(size=new_size, duration=0.05) + Animation(size=old_size, duration=0.05)
            zoom &= Animation(pos=new_pos, duration=0.05) + Animation(pos=old_pos, duration=0.05)

            self.anim_play = True
            zoom.bind(on_complete=lambda *_: setattr(self, "anim_play", False))
            zoom.start(self)

        else:
            self.defeated()
            app = App.get_running_app()

            if self.diamond_index + 1 < len(app.LEVELS[app.LEVEL]):
                self.diamond_index += 1
                Clock.schedule_once(self.new_diamond, 1.2)
            else:
                Clock.schedule_once(self.GAME_SCREEN.level_complete, 1.2)

        return True


class Game(Screen):
    score = NumericProperty(0)

    def on_pre_enter(self, *args):
        self.score = 0
        App.get_running_app().LEVEL = 0
        self.ids.level_complete.opacity = 0
        self.ids.diamond.diamond_index = 0

    def on_enter(self, *args):
        self.ids.diamond.new_diamond()

    def level_complete(self, *args):
        self.ids.level_complete.opacity = 1

    def go_home(self):
        self.manager.current = "menu"
        self.manager.transition.direction = "right"


class ClickerApp(App):
    LEVEL = 0

    DIAMONDS = {
        "diamond1": {"source": "assets/images/diamond_1.png", "hp": 10},
        "diamond2": {"source": "assets/images/diamond_2.png", "hp": 20},
    }

    LEVELS = [
        ["diamond1", "diamond1", "diamond2"]
    ]

    def build(self):
        sm = ScreenManager()
        sm.add_widget(Menu(name="menu"))
        sm.add_widget(Game(name="game"))
        sm.add_widget(Settings(name="settings"))
        return sm


if platform != "android":
    Window.size = (450, 900)

if __name__ == "__main__":
    ClickerApp().run()