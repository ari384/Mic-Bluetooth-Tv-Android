import socket
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.utils import platform
from jnius import autoclass

if platform == 'android':
    from android.permissions import request_permissions, Permission

class KaraokeTVApp(App):
    def get_local_ip(self):
        """Mengambil alamat IP lokal TV di jaringan Wi-Fi / LAN"""
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            # Menghubungi alamat dummy untuk membaca antarmuka jaringan aktif (tanpa kirim data)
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

        layout = BoxLayout(orientation='vertical', padding=50, spacing=25)
        
        # Label Penampil IP TV Otomatis
        tv_ip = self.get_local_ip()
        self.ip_label = Label(
            text=f'IP TV Anda: [b]{tv_ip}[/b]  (Port: 5005)',
            markup=True,
            font_size='26sp',
            size_hint_y=0.25
        )
        layout.add_widget(self.ip_label)

        # Tombol Mulai
        btn_start = Button(text='MULAI KARAOKE (BACKGROUND)', font_size='28sp', size_hint_y=0.35)
        btn_start.bind(on_press=self.start_service)
        layout.add_widget(btn_start)
        
        # Tombol Berhenti
        btn_stop = Button(text='MATIKAN MIKROFON', font_size='28sp', size_hint_y=0.35)
        btn_stop.bind(on_press=self.stop_service)
        layout.add_widget(btn_stop)

        return layout

    def start_service(self, instance):
        if platform == 'android':
            service = autoclass('org.kivy.android.PythonService')
            mActivity = autoclass('org.kivy.android.PythonActivity').mActivity
            service.start(mActivity, 'karaokeservice', 'Karaoke Aktif', 'Mikrofon Bluetooth & Wi-Fi aktif', '')
            self.ip_label.text = f'Status: [b]AKTIF[/b] | Hubungkan HP ke IP: [b]{self.get_local_ip()}[/b]'

    def stop_service(self, instance):
        if platform == 'android':
            service = autoclass('org.kivy.android.PythonService')
            mActivity = autoclass('org.kivy.android.PythonActivity').mActivity
            service.stop(mActivity)
            self.ip_label.text = f'Status: [b]MATI[/b] | IP TV Anda: [b]{self.get_local_ip()}[/b]'

if __name__ == '__main__':
    KaraokeTVApp().run()

