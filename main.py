import socket
from kivy.config import Config
Config.set('kivy', 'exit_on_escape', '0')  # Wajib agar tombol Back remote bisa ditangkap kode Python

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.utils import platform
from jnius import autoclass

if platform == 'android':
    from android.permissions import request_permissions, Permission

class KaraokeTVApp(App):
    def get_local_ip(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(('8.8.8.8', 80))
            ip = s.getsockname()[0]
        except Exception:
            ip = 'Tidak terhubung ke Wi-Fi / LAN'
        finally:
            s.close()
        return ip

    def build(self):
        
        if platform == 'android':
            request_permissions([
                Permission.INTERNET,
                Permission.RECORD_AUDIO,
                Permission.BLUETOOTH,
                Permission.BLUETOOTH_CONNECT,
                Permission.MODIFY_AUDIO_SETTINGS
            ])

        self.selected_index = 0
        layout = BoxLayout(orientation='vertical', padding=50, spacing=25)
        
        tv_ip = self.get_local_ip()
        self.ip_label = Label(
            text=f'Menyiapkan Karaoke...\nIP TV Anda: [b]{tv_ip}[/b]',
            markup=True,
            font_size='26sp',
            size_hint_y=0.35
        )
        layout.add_widget(self.ip_label)

        self.btn_start = Button(text='MULAI KARAOKE (BACKGROUND)', font_size='28sp', size_hint_y=0.32)
        self.btn_start.bind(on_press=self.start_service)
        layout.add_widget(self.btn_start)
        
        self.btn_stop = Button(text='MATIKAN & KELUAR', font_size='28sp', size_hint_y=0.32)
        self.btn_stop.bind(on_press=self.stop_and_exit)
        layout.add_widget(self.btn_stop)

        self.buttons = [self.btn_start, self.btn_stop]
        self.update_focus()

        Window.bind(on_keyboard=self.on_android_back)
        Window.bind(on_key_up=self.on_remote_key_up)

        # Otomatis aktifkan layanan 1 detik setelah aplikasi dibuka
        Clock.schedule_once(lambda dt: self.start_service(None), 1.0)
        return layout

    def update_focus(self):
        for i, btn in enumerate(self.buttons):
            if i == self.selected_index:
                btn.background_color = (0.1, 0.7, 0.3, 1)
            else:
                btn.background_color = (0.35, 0.35, 0.35, 1)

    def on_remote_key(self, window, key, scancode, codepoint, modifier):
        # Tombol Back di remote Android TV (key 27 atau scancode 4 / 158) -> Langsung matikan & keluar
        if key == 27 or scancode in (4, 158):
            self.stop_and_exit(None)
            return True
        # Panah Atas / Bawah remote
        if key in (273, 274, 19, 20) or scancode in (103, 108, 19, 20):
            self.selected_index = (self.selected_index + 1) % len(self.buttons)
            self.update_focus()
            return True
        return False

    def on_remote_key_up(self, window, key, scancode):
        # Tombol OK / Enter remote
        if key in (13, 23, 32, 271, 160) or scancode in (23, 66, 96, 28, 353):
            self.buttons[self.selected_index].trigger_action(duration=0.1)
            return True
        return False

    def start_service(self, instance):
        if platform == 'android':
            try:
                mActivity = autoclass('org.kivy.android.PythonActivity').mActivity
                ServiceClass = autoclass('org.mickaraoke.mickaraoke.ServiceKaraokeservice')
                ServiceClass.start(mActivity, '')
                self.ip_label.text = (
                    f'Status: [color=00ff00][b]AKTIF[/b][/color] | IP TV: [b]{self.get_local_ip()}[/b]\n'
                    f'[size=20sp]Tekan HOME untuk buka YouTube • Tekan BACK untuk Matikan[/size]'
                )
            except Exception as e:
                self.ip_label.text = f'Gagal mulai: {e}'

    def stop_and_exit(self, instance):
        if platform == 'android':
            try:
                mActivity = autoclass('org.kivy.android.PythonActivity').mActivity
                ServiceClass = autoclass('org.mickaraoke.mickaraoke.ServiceKaraokeservice')
                ServiceClass.stop(mActivity)
            except Exception:
                pass
        App.get_running_app().stop()
    def on_android_back(self, window, key, *args):
        # 27 = ESC/Back standar, 1001 = Android Back Button khusus
        if key in (27, 1001):
            self.stop_and_exit(None)
            return True
        return False

if __name__ == '__main__':
    KaraokeTVApp().run()
