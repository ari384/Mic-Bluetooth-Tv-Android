from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.utils import platform
from jnius import autoclass

if platform == 'android':
    from android.permissions import request_permissions, Permission

class KaraokeTVApp(App):
    def build(self):
        if platform == 'android':
            request_permissions([
                Permission.RECORD_AUDIO,
                Permission.BLUETOOTH,
                Permission.BLUETOOTH_CONNECT,
                Permission.MODIFY_AUDIO_SETTINGS
            ])

        layout = BoxLayout(orientation='vertical', padding=50, spacing=30)
        
        btn_start = Button(text='MULAI KARAOKE (BACKGROUND)', font_size='28sp')
        btn_start.bind(on_press=self.start_service)
        
        btn_stop = Button(text='MATIKAN MIKROFON', font_size='28sp')
        btn_stop.bind(on_press=self.stop_service)

        layout.add_widget(btn_start)
        layout.add_widget(btn_stop)
        return layout

    def start_service(self, instance):
        if platform == 'android':
            service = autoclass('org.kivy.android.PythonService')
            mActivity = autoclass('org.kivy.android.PythonActivity').mActivity
            argument = ''
            service.start(mActivity, 'karaokeservice', 'Karaoke Aktif', 'Mikrofon berjalan di latar belakang', argument)

    def stop_service(self, instance):
        if platform == 'android':
            service = autoclass('org.kivy.android.PythonService')
            mActivity = autoclass('org.kivy.android.PythonActivity').mActivity
            service.stop(mActivity)

if __name__ == '__main__':
    KaraokeTVApp().run()
