import socket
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
        
        self.btn_stop = Button(text='MATIKAN MIKROFON', font_size='28sp', size_hint_y=0.32)
        self.btn_stop.bind(on_press=self.stop_service)
        layout.add_widget(self.btn_stop)

        self.buttons = [self.btn_start, self.btn_stop]
        self.update_focus()

        # Tangkap semua variasi tombol remote Android TV (on_key_down & on_key_up)
        Window.bind(on_key_down=self.on_remote_key)
        Window.bind(on_key_up=self.on_remote_key_up)

        # OTOMATIS AKTIFKAN KARAOKE 1 DETIK SETELAH APLIKASI DIBUKA
        Clock.schedule_once(lambda dt: self.start_service(None), 1.0)
        return layout

    def update_focus(self):
        for i, btn in enumerate(self.buttons):
            if i == self.selected_index:
                btn.background_color = (0.1, 0.7, 0.3, 1)  # Hijau terang
            else:
                btn.background_color = (0.35, 0.35, 0.35, 1)  # Abu-abu

    def on_remote_key(self, window, key, scancode, codepoint, modifier):
        # Navigasi Atas (273 / scancode 103 / 19) & Bawah (274 / scancode 108 / 20)
        if key in (273, 274, 19, 20) or scancode in (103, 108, 19, 20):
            self.selected_index = (self.selected_index + 1) % len(self.buttons)
            self.update_focus()
            return True
        return False

    def on_remote_key_up(self, window, key, scancode):
        # Semua kode tombol OK / Enter / D-Pad Center pada remote Android TV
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
                self.ip_label.text = f'Status: [color=00ff00][b]AKTIF OTOMATIS[/b][/color]\nHubungkan HP ke IP: [b]{self.get_local_ip()}[/b]'
            except Exception as e:
                self.ip_label.text = f'Gagal mulai: {e}'

    def stop_service(self, instance):
        if platform == 'android':
            try:
                mActivity = autoclass('org.kivy.android.PythonActivity').mActivity
                ServiceClass = autoclass('org.mickaraoke.mickaraoke.ServiceKaraokeservice')
                ServiceClass.stop(mActivity)
                self.ip_label.text = f'Status: [color=ff5555][b]MATI[/b][/color] | IP TV: [b]{self.get_local_ip()}[/b]'
            except Exception as e:
                self.ip_label.text = f'Gagal berhenti: {e}'

if __name__ == '__main__':
    KaraokeTVApp().run()
