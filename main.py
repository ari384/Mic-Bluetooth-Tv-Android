import socket
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.core.window import Window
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
            text=f'IP TV Anda: [b]{tv_ip}[/b]  (Port: 5005)\nGunakan Panah Atas/Bawah & OK di Remote',
            markup=True,
            font_size='24sp',
            size_hint_y=0.3
        )
        layout.add_widget(self.ip_label)

        self.btn_start = Button(text='MULAI KARAOKE (BACKGROUND)', font_size='28sp', size_hint_y=0.35)
        self.btn_start.bind(on_press=self.start_service)
        layout.add_widget(self.btn_start)
        
        self.btn_stop = Button(text='MATIKAN MIKROFON', font_size='28sp', size_hint_y=0.35)
        self.btn_stop.bind(on_press=self.stop_service)
        layout.add_widget(self.btn_stop)

        self.buttons = [self.btn_start, self.btn_stop]
        self.update_focus()
        Window.bind(on_key_down=self.on_remote_key)
        return layout

    def update_focus(self):
        for i, btn in enumerate(self.buttons):
            if i == self.selected_index:
                btn.background_color = (0.1, 0.7, 0.3, 1)
            else:
                btn.background_color = (0.4, 0.4, 0.4, 1)

    def on_remote_key(self, window, key, scancode, codepoint, modifier):
        if key in (273, 274):
            self.selected_index = (self.selected_index + 1) % len(self.buttons)
            self.update_focus()
            return True
        elif key in (13, 23, 32):
            self.buttons[self.selected_index].trigger_action(duration=0.1)
            return True
        return False

    def start_service(self, instance):
        if platform == 'android':
            try:
                mActivity = autoclass('org.kivy.android.PythonActivity').mActivity
                ServiceClass = autoclass('org.mickaraoke.mickaraoke.ServiceKaraokeservice')
                ServiceClass.start(mActivity, '')
                self.ip_label.text = f'Status: [b]AKTIF[/b] | Hubungkan HP ke IP: [b]{self.get_local_ip()}[/b]'
            except Exception as e:
                self.ip_label.text = f'Gagal mulai: {e}'

    def stop_service(self, instance):
        if platform == 'android':
            try:
                mActivity = autoclass('org.kivy.android.PythonActivity').mActivity
                ServiceClass = autoclass('org.mickaraoke.mickaraoke.ServiceKaraokeservice')
                ServiceClass.stop(mActivity)
                self.ip_label.text = f'Status: [b]MATI[/b] | IP TV Anda: [b]{self.get_local_ip()}[/b]'
            except Exception as e:
                self.ip_label.text = f'Gagal berhenti: {e}'

if __name__ == '__main__':
    KaraokeTVApp().run()
